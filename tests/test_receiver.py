"""Compile the real receiver and guard against small in-memory doubles.

No Android classes below are shipped in the APK. This exercises our callbacks,
not the OS delivery mechanism, hardware buttons or manufacturer policies.
"""
import pathlib
import subprocess
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).resolve().parents[1] / "app/src/dev/assistkeep/guard"
FAKES = {
    "android.Manifest": "",
    "android.os.Build": """
        public static String MANUFACTURER="HONOR", MODEL="BKQ-AN10", DISPLAY="sample";
        public static class VERSION { public static int SDK_INT=37; }
    """,
    "android.os.UserManager": "public boolean isSystemUser(){return true;}",
    "android.os.Bundle": "",
    "android.os.PowerManager": "public boolean awake=true; public boolean isInteractive(){return awake;}",
    "android.app.KeyguardManager": """
        public boolean locked;
        public boolean isKeyguardLocked(){return locked;}
        public boolean isDeviceLocked(){return locked;}
    """,
    "android.view.WindowManager": """
        public static class LayoutParams { public static int FLAG_NOT_TOUCHABLE=1; }
        public WindowManager getDecorView(){return this;}
        public void addFlags(int f){}
        public void postDelayed(Runnable fn,int ms){}
    """,
    "android.app.Activity": """
        public boolean finishing=false;
        public int assistCalls;
        protected void onCreate(android.os.Bundle b){}
        public void onWindowFocusChanged(boolean f){}
        public void finish(){finishing=true;}
        public boolean isFinishing(){return finishing;}
        public android.view.WindowManager getWindow(){return new android.view.WindowManager();}
        public boolean showAssist(android.os.Bundle b){assistCalls++;return true;}
    """,
    "android.content.BroadcastReceiver": """
        public void onReceive(Context c, Intent i){}
        public java.util.concurrent.CountDownLatch latch=new java.util.concurrent.CountDownLatch(1);
        public class PendingResult { public void finish(){latch.countDown();} }
        public PendingResult goAsync(){return new PendingResult();}
    """,
    "android.content.Intent": """
        public static final String ACTION_BOOT_COMPLETED="android.intent.action.BOOT_COMPLETED";
        public static final String ACTION_MY_PACKAGE_REPLACED="android.intent.action.MY_PACKAGE_REPLACED";
        public static int FLAG_ACTIVITY_NEW_TASK=1, FLAG_ACTIVITY_CLEAR_TOP=2;
        public String action,pkg;
        public Intent(String s){action=s;}
        public Intent(Context c,Class<?> cls){}
        public Intent setPackage(String p){pkg=p;return this;}
        public Intent addFlags(int f){return this;}
        public String getAction(){return action;}
    """,
    "android.content.SharedPreferences": """
        public java.util.Map<String,Object> store=new java.util.HashMap<>();
        public boolean getBoolean(String k,boolean b){return (Boolean)store.getOrDefault(k,b);}
        public String getString(String k,String s){return (String)store.getOrDefault(k,s);}
        public SharedPreferences edit(){return this;}
        public SharedPreferences putString(String k,String v){store.put(k,v);return this;}
        public SharedPreferences putLong(String k,long v){store.put(k,v);return this;}
        public void apply(){}
    """,
    "android.content.ComponentName": """
        String p,n;
        public ComponentName(String p,String n){this.p=p;this.n=n;}
        public String getPackageName(){return p;}
        public String flattenToString(){return p+"/"+n;}
        public static ComponentName unflattenFromString(String x){
            if(x==null || x.indexOf('/')<1) return null;
            String[] pair=x.split("/",2);
            return new ComponentName(pair[0],pair[1].startsWith(".")?pair[0]+pair[1]:pair[1]);
        }
    """,
    "android.content.ContentResolver": """
        public java.util.Map<String,String> values=new java.util.HashMap<>();
        public java.util.List<String> writes=new java.util.ArrayList<>();
        public String switchAfterWrite;
        public boolean put(String k,String v) {
            writes.add(k); values.put(k,v);
            if(switchAfterWrite!=null) values.put("assistant",switchAfterWrite);
            return true;
        }
    """,
    "android.provider.Settings": """
        public static class Secure {
            public static String getString(android.content.ContentResolver r,String k){return r.values.get(k);}
            public static boolean putString(android.content.ContentResolver r,String k,String v){return r.put(k,v);}
        }
        public static class Global extends Secure {}
    """,
    "android.content.Context": """
        public static int MODE_PRIVATE=0;
        public boolean grant=true;
        public ContentResolver r=new ContentResolver();
        public SharedPreferences prefs=new SharedPreferences();
        public android.content.pm.PackageManager pm=new android.content.pm.PackageManager();
        public android.app.NotificationManager nm=new android.app.NotificationManager();
        public android.os.PowerManager power=new android.os.PowerManager();
        public android.app.KeyguardManager keyguard=new android.app.KeyguardManager();
        public Context getApplicationContext(){return this;}
        public SharedPreferences getSharedPreferences(String k,int m){return prefs;}
        public int checkSelfPermission(String p){return grant?0:-1;}
        public android.content.pm.PackageManager getPackageManager(){return pm;}
        public ContentResolver getContentResolver(){return r;}
        public <T> T getSystemService(Class<T> cls){
            if(cls.equals(android.os.PowerManager.class)) return cls.cast(power);
            if(cls.equals(android.app.KeyguardManager.class)) return cls.cast(keyguard);
            return cls.cast(cls.equals(android.app.NotificationManager.class)?nm:new android.os.UserManager());
        }
    """,
    "android.content.pm.ApplicationInfo": """
        public static int FLAG_SYSTEM=1,FLAG_UPDATED_SYSTEM_APP=2;
        public boolean enabled=true;
        public int flags=1;
        public String loadLabel(PackageManager p){return "Provider";}
    """,
    "android.content.pm.ServiceInfo": """
        public String packageName,name,permission="android.permission.BIND_VOICE_INTERACTION";
        public boolean enabled=true,exported=true;
        public ApplicationInfo applicationInfo=new ApplicationInfo();
        public Metadata metaData=new Metadata();
        public static class Metadata {public int getInt(String k,int d){return 1;}}
    """,
    "android.content.pm.ResolveInfo": "public ServiceInfo serviceInfo=new ServiceInfo();",
    "android.content.pm.PackageManager": """
        public static int PERMISSION_GRANTED=0, GET_META_DATA=128, MATCH_DISABLED_COMPONENTS=512;
        public static int COMPONENT_ENABLED_STATE_DISABLED_USER=3;
        public boolean disabled=true;
        public int lookups=0;
        public static class NameNotFoundException extends Exception {}
        public ApplicationInfo getApplicationInfo(String p,int flags) throws NameNotFoundException {
            lookups++;
            ApplicationInfo y=new ApplicationInfo(); y.enabled=!disabled; return y;
        }
        public int getApplicationEnabledSetting(String p){return disabled?3:0;}
        public java.util.List<ResolveInfo> queryIntentServices(android.content.Intent i,int flags){
            ResolveInfo info=new ResolveInfo(); info.serviceInfo.packageName=i.pkg;
            info.serviceInfo.name=i.pkg+".Service";
            return java.util.Collections.singletonList(info);
        }
    """,
    "android.service.voice.VoiceInteractionService": """
        public static String SERVICE_INTERFACE="android.service.voice.VoiceInteractionService";
        public static String SERVICE_META_DATA="android.voice_interaction";
    """,
    "android.app.NotificationManager": """
        public static int IMPORTANCE_DEFAULT=3;
        public int notices=0;
        public NotificationChannel getNotificationChannel(String name){return null;}
        public boolean areNotificationsEnabled(){return true;}
        public void createNotificationChannel(NotificationChannel c){}
        public void cancel(int id){}
        public void notify(int id, Notification n){notices++;}
    """,
    "android.app.NotificationChannel": """
        public NotificationChannel(String id,String name,int level){}
        public int getImportance(){return 3;}
    """,
    "android.app.Notification": """
        public static class Builder {
            public Builder(android.content.Context c,String id){}
            public Builder setSmallIcon(int i){return this;}
            public Builder setContentTitle(String s){return this;}
            public Builder setContentText(String s){return this;}
            public Builder setContentIntent(PendingIntent p){return this;}
            public Builder setAutoCancel(boolean b){return this;}
            public Builder setOnlyAlertOnce(boolean b){return this;}
            public Builder setStyle(BigTextStyle s){return this;}
            public Notification build(){return new Notification();}
        }
        public static class BigTextStyle {public BigTextStyle bigText(String s){return this;}}
    """,
    "android.app.PendingIntent": """
        public static int FLAG_IMMUTABLE=1,FLAG_UPDATE_CURRENT=2;
        public static PendingIntent getActivity(android.content.Context c,int id,android.content.Intent i,int f){
            return new PendingIntent();
        }
    """,
    "dev.assistkeep.guard.StatusActivity": "",
    "dev.assistkeep.guard.R": "public static class drawable { public static int tile=1; }",
}

TEST = """
    static final String A="test.first/test.first.Service", B="test.second/test.second.Service";
    static final String VOICE="voice_interaction_service";
    static final String BOOT=android.content.Intent.ACTION_BOOT_COMPLETED;
    static final String UPDATE=android.content.Intent.ACTION_MY_PACKAGE_REPLACED;
    static void check(boolean c){if(!c) throw new AssertionError();}
    static void send(android.content.Context c,String action) throws Exception {
        CheckReceiver receiver=new CheckReceiver();
        receiver.onReceive(c,new android.content.Intent(action));
        if (!"HONOR".equalsIgnoreCase(android.os.Build.MANUFACTURER)) {
            check(receiver.latch.getCount()==1);
            return;
        }
        check(receiver.latch.await(3,java.util.concurrent.TimeUnit.SECONDS));
        check(!c.r.writes.contains("assistant"));
    }
    public static void main(String[] args) throws Exception {
        android.content.Context c=new android.content.Context();
        c.r.values.put("assistant",A);
        send(c,BOOT);
        check(c.r.writes.size()==3 && c.r.values.get(VOICE).equals(A));
        check(c.r.values.get("power_button_long_press").equals("5"));
        check(c.r.values.get("invoke_hivoice_keypress_type").equals("none"));
        c.r.writes.clear();
        send(c,BOOT);
        check(c.r.writes.isEmpty());
        c.r.values.put("assistant","test.second/.Service");
        send(c,UPDATE);
        check(c.r.writes.size()==1 && c.r.values.get(VOICE).equals(B));
        c.r.writes.clear();
        c.r.values.remove("assistant");
        send(c,BOOT);
        check(c.r.writes.isEmpty());
        c.r.values.put("assistant",A);
        c.pm.disabled=false;
        int n=c.nm.notices;
        send(c,BOOT);
        check(c.nm.notices>n && c.r.writes.isEmpty());
        c.pm.disabled=true;
        c.grant=false;
        send(c,BOOT);
        check(c.r.writes.isEmpty());
        c.grant=true;
        c.prefs.store.put("repair",false);
        send(c,UPDATE);
        check(c.r.writes.isEmpty());
        // A one-time restore must not turn on automatic changes or apply a stale selection.
        Policy.Snapshot before=Guard.inspect(c);
        c.r.values.put("assistant",B);
        check(!Guard.restoreOnce(c,before) && c.r.writes.isEmpty());
        c.r.values.put("assistant",A);
        check(Guard.restoreOnce(c,Guard.inspect(c)) && !Guard.auto(c));
        check(c.r.writes.size()==1 && c.r.values.get(VOICE).equals(A));
        c.r.writes.clear();
        c.r.values.put(VOICE,B);
        c.prefs.store.put("repair",true);
        c.r.values.remove("power_button_long_press");
        c.r.switchAfterWrite=B;
        send(c,BOOT);
        check(c.r.writes.size()==1 && c.r.values.get(VOICE).equals(B));
        c.r.writes.clear();
        android.os.Build.VERSION.SDK_INT=38;
        c.r.values.clear();
        c.r.values.put("assistant",A);
        send(c,BOOT);
        check(c.r.writes.isEmpty());
        android.os.Build.VERSION.SDK_INT=36;
        int count=c.pm.lookups, notices=c.nm.notices;
        for(String maker:new String[]{"Xiaomi","Redmi","POCO","OPPO","vivo","iQOO","HUAWEI","OnePlus"}) {
            android.os.Build.MANUFACTURER=maker;
            c.r.values.clear();
            c.r.values.put("assistant",A);
            send(c,BOOT);
            boolean outside=maker.equals("HUAWEI") || maker.equals("OnePlus");
            check(Guard.inspect(c).state()==(outside ? Policy.State.UNSUPPORTED : Policy.State.REVIEW));
            c.r.values.put(VOICE,A);
            c.r.values.put("power_button_long_press","5");
            send(c,UPDATE);
            check(Guard.run(c,"manual",true).state()==(outside ? Policy.State.UNSUPPORTED : Policy.State.VERIFY));
            c.r.values.put("assistant",B);
            check(Guard.inspect(c).state()==(outside ? Policy.State.UNSUPPORTED : Policy.State.REVIEW));
            c.r.values.remove("assistant");
            check(Guard.inspect(c).state()==(outside ? Policy.State.UNSUPPORTED : Policy.State.SELECT));
            check(c.r.writes.isEmpty() && c.pm.lookups==count && c.nm.notices==notices);
        }
        android.os.Build.MANUFACTURER="OPPO";
        android.os.Build.MODEL="PMX110";
        android.os.Build.VERSION.SDK_INT=37;
        c.r.values.put("assistant",A); c.r.values.put(VOICE,A);
        c.r.values.remove("power_button_long_press");
        c.r.values.put(Policy.OPPO_WAKE,"1");
        send(c,BOOT);
        check(!Guard.inspect(c).canShow(true));
        c.r.values.put(Policy.OPPO_WAKE,"0");
        check(Guard.inspect(c).canShow(true));
        c.r.values.put("assistant",B);
        check(!Guard.inspect(c).canShow(true));
        c.r.values.put(VOICE,B);
        check(Guard.inspect(c).canShow(true));
        send(c,UPDATE);
        c.r.values.remove("assistant");
        check(!Guard.inspect(c).canShow(true));
        check(c.r.writes.isEmpty() && c.nm.notices==notices);
        for(String mode:new String[]{"normal","switched","lock","sleep","paused","none","changed",
                                     "xiaobu","recreate","unknown","wrongModel"}) {
            LongPressActivity a=new LongPressActivity();
            a.r.values.put("assistant",A); a.r.values.put(VOICE,A); a.r.values.put(Policy.OPPO_WAKE,"0");
            if(mode.equals("paused")) a.prefs.store.put("allowPress",false);
            if(mode.equals("xiaobu")) a.r.values.put(Policy.OPPO_WAKE,"1");
            if(mode.equals("none")) a.r.values.remove("assistant");
            if(mode.equals("sleep")) a.power.awake=false;
            if(mode.equals("unknown")) a.r.values.put("power_button_long_press","9");
            if(mode.equals("wrongModel")) android.os.Build.MODEL="other";
            a.onCreate(mode.equals("recreate")?new android.os.Bundle():null);
            a.onWindowFocusChanged(false);
            check(a.assistCalls==0);
            if(mode.equals("changed") || mode.equals("switched")) a.r.values.put("assistant",B);
            if(mode.equals("switched")) a.r.values.put(VOICE,B);
            if(mode.equals("lock")) a.keyguard.locked=true;
            a.onWindowFocusChanged(true);
            a.onWindowFocusChanged(true);
            check(a.assistCalls==((mode.equals("normal") || mode.equals("switched"))?1:0));
            check(a.r.writes.isEmpty());
            android.os.Build.MODEL="PMX110";
        }
    }
"""


class ReceiverTest(unittest.TestCase):
    def test_real_receiver_with_in_memory_android_doubles(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp=pathlib.Path(directory)
            sources=[SOURCE/f for f in ("Policy.java","Guard.java","CheckReceiver.java","LongPressActivity.java")]
            for full,body in {**FAKES,"dev.assistkeep.guard.CallbackTest":TEST}.items():
                package,_,name=full.rpartition(".")
                path=tmp/(name+".java")
                parent=" extends android.content.Context" if full=="android.app.Activity" else ""
                path.write_text("package "+package+"; public class "+name+parent+" {"+body+"}",encoding="utf-8")
                sources.append(path)
            subprocess.run(["javac","--release","8","-encoding","UTF-8","-d",tmp,*sources],check=True)
            subprocess.run(["java","-cp",tmp,"dev.assistkeep.guard.CallbackTest"],check=True,timeout=30)
