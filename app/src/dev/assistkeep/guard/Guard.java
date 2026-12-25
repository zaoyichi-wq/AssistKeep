package dev.assistkeep.guard;

import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.os.*;
import android.provider.Settings;
import android.service.voice.VoiceInteractionService;

import static dev.assistkeep.guard.Policy.*;

/** Inspects the system selection. Only the supported HONOR path can repair settings. */
final class Guard {
    private static final String WRITE = "android.permission.WRITE_SECURE_SETTINGS";
    private static final String CHANNEL = "assist_status";
    private static final int NOTICE = 310;
    private static final String KEY = "invoke_hivoice_keypress_type";
    private static final String POWER = "power_button_long_press";
    private static final String VOICE = "voice_interaction_service";

    static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences("checks", Context.MODE_PRIVATE);
    }
    static boolean auto(Context c) { return prefs(c).getBoolean("repair",true); }
    static boolean writable(Context c) {
        return c.checkSelfPermission(WRITE) == PackageManager.PERMISSION_GRANTED;
    }
    static boolean alerts(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        NotificationChannel channel = nm.getNotificationChannel(CHANNEL);
        return nm.areNotificationsEnabled() && (channel == null || channel.getImportance()!=0);
    }
    private static String normalized(String flat) {
        ComponentName component = flat==null ? null : ComponentName.unflattenFromString(flat);
        return component==null ? flat : component.flattenToString();
    }
    private static void resolve(PackageManager pm, Snapshot s) {
        if (!validTarget(s.target,s.selectedPackage)) return;
        Intent i=new Intent(VoiceInteractionService.SERVICE_INTERFACE).setPackage(s.selectedPackage);
        for (ResolveInfo info : pm.queryIntentServices(i,PackageManager.GET_META_DATA)) {
            ServiceInfo svc=info.serviceInfo;
            if (svc==null || svc.applicationInfo==null) continue;
            String component=new ComponentName(svc.packageName,svc.name).flattenToString();
            if (!compatible(s.target,svc.packageName,component,svc.enabled && svc.applicationInfo.enabled,
                    svc.exported,svc.permission,svc.metaData!=null &&
                    svc.metaData.getInt(VoiceInteractionService.SERVICE_META_DATA,0)!=0)) continue;
            s.verified=true;
            String label=svc.applicationInfo.loadLabel(pm).toString().replaceAll("[\\p{Cc}\\p{Cf}]"," ");
            s.label=label.length()>18?label.substring(0,17)+"…":label;
            return;
        }
    }

    static Snapshot inspect(Context c) {
        Snapshot s = new Snapshot();
        try {
            PackageManager pm = c.getPackageManager();
            ContentResolver r = c.getContentResolver();
            if (!c.getSystemService(UserManager.class).isSystemUser()) return s;
            s.supported=supports(Build.MANUFACTURER,Build.MODEL,Build.VERSION.SDK_INT,true);
            s.family=family(Build.MANUFACTURER);
            if (!s.supported && s.family==null) return s;
            if (s.supported) {
                s.writable = writable(c);
                ApplicationInfo y = pm.getApplicationInfo(YO,PackageManager.MATCH_DISABLED_COMPONENTS);
                s.systemYoyo = (y.flags & (ApplicationInfo.FLAG_SYSTEM|ApplicationInfo.FLAG_UPDATED_SYSTEM_APP))!=0;
                s.disabled = !y.enabled && pm.getApplicationEnabledSetting(YO)==PackageManager.COMPONENT_ENABLED_STATE_DISABLED_USER;
                s.key=Settings.Secure.getString(r,KEY);
            }
            s.target=normalized(Settings.Secure.getString(r,"assistant"));
            ComponentName choice=s.target==null?null:ComponentName.unflattenFromString(s.target);
            s.selectedPackage=choice==null?null:choice.getPackageName();
            resolve(pm,s);
            s.voice=normalized(Settings.Secure.getString(r,VOICE));
            s.power=Settings.Global.getString(r,POWER);
            if ("OPPO".equals(s.family)) {
                s.colorKey=colorKey(Build.MANUFACTURER,Build.MODEL,Build.VERSION.SDK_INT);
                try { s.oppoWake=Settings.Secure.getString(r,OPPO_WAKE); }
                catch (SecurityException denied) { s.oppoWake="unavailable"; }
            }
        } catch (PackageManager.NameNotFoundException | RuntimeException e) {
            s.unknown=true;
        }
        return s;
    }

    private static boolean repair(Context c, Snapshot s) {
        ContentResolver r=c.getContentResolver();
        if (!s.samePlan(inspect(c))) return false;
        // Revalidate before every write. Never take over a different assistant.
        if (!"none".equals(s.key)) {
            if (!Settings.Secure.putString(r,KEY,"none")) return false;
            s.key="none";
        }
        if (!"5".equals(s.power)) {
            if (!s.samePlan(inspect(c)) || !Settings.Global.putString(r,POWER,"5")) return false;
            s.power="5";
        }
        if (!s.target.equals(s.voice)) {
            if (!s.samePlan(inspect(c)) || !Settings.Secure.putString(r,VOICE,s.target)) return false;
        }
        return inspect(c).state()==State.OK;
    }

    static synchronized boolean restoreOnce(Context c,Snapshot previous) {
        try { return repair(c,previous); } catch(RuntimeException denied) { return false; }
    }
    static synchronized Snapshot run(Context c,String source,boolean requestRepair) {
        Snapshot s=inspect(c);
        if (s.family!=null || !"HONOR".equalsIgnoreCase(Build.MANUFACTURER)
                || !"BKQ-AN10".equals(Build.MODEL)) return s;
        boolean done=false;
        if (requestRepair && s.state()==State.REPAIR) {
            try { done=repair(c,s); } catch (RuntimeException ignored) { /* re-read below */ }
            s=inspect(c);
        }
        SharedPreferences p=prefs(c);
        String version=Build.DISPLAY;
        boolean changed=!p.getString("os",version).equals(version);
        String result=done ? "已修复并复查" : label(s.state());
        p.edit().putString("os",version).putLong("when",System.currentTimeMillis())
            .putString("last", source+" · "+result).apply();
        if (s.state()!=State.OK || changed || done) {
            try { notifyUser(c,s,changed,done); } catch (RuntimeException ignored) { }
        } else {
            c.getSystemService(NotificationManager.class).cancel(NOTICE);
        }
        return s;
    }
    static String label(State st) {
        switch(st) {
            case OK: return "配置正常";
            case VERIFY: return "已设为默认助理";
            case REVIEW: return "请检查长按设置";
            case ADB: return "YOYO 可能接管长按";
            case REPAIR: return "长按设置有变化";
            case SELECT: return "请选择可用的数字助理";
            case PERMISSION: return "长按设置有变化";
            case UNSUPPORTED: return "当前设备暂不支持";
            case CHECK: return "长按已设为其他操作";
            default: return "未能读取完整配置";
        }
    }
    static String advice(State st) {
        switch(st) {
            case OK: return "长按电源键，打开你选的助理。想换一个，随时可以在系统设置里切换。";
            case VERIFY: return "长按电源键试一下。如果打开的应用不对，请检查快捷操作。";
            case REVIEW: return "请解锁后长按电源键，确认打开的是你选的助理。";
            case ADB: return "打开面板查看停用 YOYO 对语音和翻译功能的影响。";
            case REPAIR: return "打开面板查看哪些设置变了，确认后可以恢复。";
            case PERMISSION: return "打开面板，使用 Shizuku 恢复长按设置。";
            case SELECT: return "请在系统设置里选一个支持语音交互的应用。";
            case CHECK: return "请在系统设置里查看「长按电源键」。已保留当前操作。";
            default: return "无法确认当前系统或助理服务，未更改设置。";
        }
    }
    static PendingIntent panel(Context c) {
        return PendingIntent.getActivity(c,0,new Intent(c,StatusActivity.class)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP),
            PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
    }
    private static void notifyUser(Context c,Snapshot s,boolean changed,boolean done) {
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CHANNEL,"助理状态",NotificationManager.IMPORTANCE_DEFAULT));
        if (!alerts(c)) return;
        String title=done ? "已修复长按助理配置" : label(s.state());
        String detail=(changed ? "检测到系统版本变化。" : "")+advice(s.state());
        Notification n=new Notification.Builder(c,CHANNEL)
            .setSmallIcon(R.drawable.tile).setContentTitle(title).setContentText(detail)
            .setContentIntent(panel(c)).setAutoCancel(true).setOnlyAlertOnce(true)
            .setStyle(new Notification.BigTextStyle().bigText(detail)).build();
        nm.notify(NOTICE,n);
    }
}
