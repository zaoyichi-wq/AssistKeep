package dev.assistkeep.guard;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
import static dev.assistkeep.guard.PanelPlan.Task;

public final class StatusActivity extends Activity {
    private static final int INK=0xff14312e, GREEN=0xff00695b, GREY=0xff516564, AMBER=0xff824400;
    private LinearLayout root;
    private int dp(int n){ return Math.round(getResources().getDisplayMetrics().density*n); }
    private LinearLayout box(int color,int pad,int margin){
        LinearLayout v=new LinearLayout(this);
        v.setOrientation(LinearLayout.VERTICAL);
        v.setPadding(dp(pad),dp(pad),dp(pad),dp(pad));
        v.setBackground(bg(color,20));
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.topMargin=dp(margin);
        root.addView(v,p);
        return v;
    }
    private GradientDrawable bg(int color,int radius){
        GradientDrawable d=new GradientDrawable();
        d.setCornerRadius(dp(radius));
        d.setColor(color); return d;
    }
    private TextView text(LinearLayout parent,String msg,float size,int color,boolean bold,int gap) {
        TextView v=new TextView(this); v.setText(msg); v.setTextColor(color);
        v.setTextSize(size); v.setIncludeFontPadding(false);
        if(bold)v.setTypeface(Typeface.DEFAULT_BOLD);
        v.setLineSpacing(dp(2),1);
        v.setPadding(0,dp(gap),0,0);
        parent.addView(v,new LinearLayout.LayoutParams(-1,-2)); return v;
    }
    private void row(LinearLayout parent,String label,String result,boolean good){
        LinearLayout line=new LinearLayout(this); line.setGravity(Gravity.CENTER_VERTICAL);
        TextView a=text(line,label,15,INK,false,0);
        a.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1));
        TextView b=text(line,result,14,good?GREEN:AMBER,true,0);
        b.setGravity(Gravity.END);
        b.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1.15f));
        line.setPadding(0,dp(10),0,dp(10));
        parent.addView(line,new LinearLayout.LayoutParams(-1,-2));
    }
    private void action(String name,boolean main,View.OnClickListener fn){
        Button b=new Button(this); b.setText(name); b.setTextSize(16);
        b.setBackground(bg(main?GREEN:0xffe3eeeb,14)); b.setTextColor(main?Color.WHITE:GREEN);
        b.setPadding(dp(12),dp(10),dp(12),dp(10)); b.setAllCaps(false);
        b.setMinHeight(dp(52)); b.setElevation(0);
        b.setFilterTouchesWhenObscured(true);
        b.setOnClickListener(fn);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
        lp.topMargin=dp(main?20:10); root.addView(b,lp);
    }
    private void launch(Intent i) {
        try { startActivity(i); }
        catch(ActivityNotFoundException | SecurityException e) {
            Toast.makeText(this,"请从系统设置打开对应页面",Toast.LENGTH_LONG).show();
        }
    }
    private void chooseAssistant() {
        try { startActivity(new Intent(Settings.ACTION_VOICE_INPUT_SETTINGS)); }
        catch(ActivityNotFoundException | SecurityException e) {
            launch(new Intent(Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS));
        }
    }
    private void details() {
        launch(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName())));
    }
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        // Remove development-build pairing data on upgrade. No wireless client remains.
        new android.util.AtomicFile(new java.io.File(getNoBackupFilesDir(),"local-adb")).delete();
        Guard.prefs(this).edit().remove("connectPort").remove("pairResult").apply();
        getSystemService(NotificationManager.class).deleteNotificationChannel("local_pair");
        ScrollView scroll=new ScrollView(this);
        scroll.setFillViewport(true);
        root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(root,new ScrollView.LayoutParams(-1,-2));
        scroll.setOnApplyWindowInsetsListener((view,insets)->{
            android.graphics.Insets edge=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            int x=Math.max(dp(20),(view.getWidth()-dp(540))/2);
            root.setPadding(x+edge.left,edge.top+dp(20),x+edge.right,edge.bottom+dp(24));
            return insets;
        });
        setContentView(scroll);
        if(!Guard.prefs(this).contains("os"))
            Guard.prefs(this).edit().putString("os",android.os.Build.DISPLAY).apply();
    }
    @Override protected void onResume(){ super.onResume(); render(); }

    private void openTask(String name){
        launch(new Intent(this,SetupActivity.class).putExtra("page",name));
    }
    private void oneTime(PanelPlan plan){
        AlertDialog d=new AlertDialog.Builder(this).setTitle(plan.actionName(Task.FIX))
            .setMessage(plan.changes(Task.FIX)+"只执行这一次，自动恢复开关不变。")
            .setNegativeButton("取消",null).setPositiveButton(plan.actionName(Task.FIX),(v,i)->{
                boolean done=Guard.restoreOnce(this,plan.s);
                render();
                Toast.makeText(this,done?"已恢复长按设置":"未能恢复，已刷新当前状态。",Toast.LENGTH_LONG).show();
            }).show();
        d.getButton(AlertDialog.BUTTON_POSITIVE).setFilterTouchesWhenObscured(true);
    }
    private void toggle(LinearLayout card,String label,String key,boolean initial,String on,String off){
        Switch sw=new Switch(this);
        sw.setText(label);sw.setTextSize(16);sw.setTextColor(INK);
        sw.setMinHeight(dp(48));sw.setSwitchPadding(dp(12));
        sw.setFilterTouchesWhenObscured(true);
        sw.setChecked(initial);
        card.addView(sw,new LinearLayout.LayoutParams(-1,-2));
        TextView state=text(card,initial?on:off,14,GREEN,true,4);
        sw.setOnCheckedChangeListener((v,value)->{
            Guard.prefs(this).edit().putBoolean(key,value).apply();
            state.setText(value?on:off);
        });
    }
    private void automatic(PanelPlan plan){
        LinearLayout card=box(Color.WHITE,16,16);
        if(plan.s.writable){
            toggle(card,"自动恢复长按设置","repair",Guard.auto(this),
                "已开启 · 设置变化时尝试恢复","已关闭 · 不会自动修改设置");
        }else{
            text(card,"自动恢复长按设置",16,INK,true,0);
            text(card,"未授权 · 只检查，不修改",14,GREY,false,6);
        }
        text(card,"开启后，如果长按设置被改动，开机或 AssistKeep 更新时会尝试把按键和语音服务恢复到当前默认助理。",14,GREY,false,9);
        text(card,"关闭后只检查，允许通知时会提醒你。不会替你换助理或自动停用 YOYO。"+(plan.s.writable?"关闭不会撤销已授予的写入权限。":""),14,GREY,false,8);
        if(plan.offerGrant())action("了解自动恢复所需权限",false,v->openTask("grant"));
    }
    private void render(){
        root.removeAllViews();
        Policy.Snapshot s=Guard.inspect(this);
        PanelPlan p=new PanelPlan(s);
        Policy.State state=s.state();
        boolean ok=state==Policy.State.OK;
        boolean pause=!Guard.prefs(this).getBoolean("allowPress",true);
        boolean oppo="OPPO".equals(s.family);
        boolean wake="1".equals(s.oppoWake), off="0".equals(s.oppoWake);
        text(root,"ASSISTKEEP     /     1.3.1",12,GREEN,true,0).setLetterSpacing(.11f);
        text(root,"长按电源键",27,INK,true,6);
        String title=Guard.label(state),note=Guard.advice(state);
        if(ok)note="长按会打开 "+s.label+"。以后更换默认助理，按键也会跟着变。";
        else if(state==Policy.State.SELECT){
            note=s.target==null || s.target.isEmpty()?"先在系统设置中选择希望长按打开的应用。":
                Policy.YO.equals(s.selectedPackage) && p.honor?"当前选择了 YOYO。想换成其他助理，请先在系统里选择。":
                "当前应用没有可用的语音助理服务。请重新选择支持数字助理的应用。";
        }else if(p.change==Task.DISABLE){
            title="YOYO 可能接管长按";
            note="你选了 "+s.label+"。要让按键一直跟随这个选择，需要停用整个 YOYO 智能体。部分语音、翻译和 AI 键功能会受影响。";
        }else if(p.change==Task.FIX){
            title=p.hot?"语音服务与选择不一致":"长按没有指向默认助理";
            note=p.hot?"将语音服务同步到 "+s.label+"，电源键设置不变。":"恢复后，长按电源键会跟随你选的 "+s.label+"。";
        }else if(p.color){
            if(!p.synced){title="语音服务与选择不一致";note="请在系统里重新选择数字助理，等语音服务切换后再试。";}
            else if(wake){title="长按由小布接管";note="想用 "+s.label+"，可以只关闭小布的按键唤醒，再由本机辅助程序转接长按。小布应用会保留。";}
            else if(off){title=pause?"已暂停长按转接":"小布按键唤醒已关闭";note=pause?"重新打开下方开关即可允许响应。":"解锁后长按，试试能否打开 "+s.label+"。重启后需要重新启动转接。";}
            else {title="无法确认小布按键状态";note="请在系统设置里搜索「小布唤醒」，查看电源键开关。";}
        }else if(s.family!=null && !s.unknown){
            String path=oppo?"「小布唤醒」或「长按电源键」":"小米".equals(s.family)?"「快捷手势」":"「按键唤醒」";
            title="已选择 "+s.label;
            note="请长按电源键试一下。若打开了其他应用，在系统设置中搜索"+path+"。此机型仅显示设置。";
        }
        LinearLayout summary=box(ok?0xffd9f3e8:0xffffeed5,17,16);
        text(summary,title,20,ok?GREEN:AMBER,true,0);
        text(summary,note,15,INK,false,7);
        if(state==Policy.State.UNSUPPORTED || state==Policy.State.UNKNOWN){
            action("查看应用信息",false,v->details());return;
        }
        LinearLayout card=box(Color.WHITE,15,14);
        row(card,"默认数字助理",p.choice(),p.selected);
        row(card,oppo?"系统长按设置":"电源键长按",p.power(),p.hot);
        row(card,"语音服务",p.voice(),p.synced);
        if(p.honor)row(card,"YOYO 智能体",s.disabled?"已停用":"未停用",s.disabled);
        if(oppo && (p.color || s.oppoWake!=null))row(card,"小布按键唤醒",wake?"已开启":off?"已关闭":"未确认",off);
        if(p.honor && p.change!=null){
            action(p.change==Task.DISABLE?"查看停用 YOYO 的影响":p.actionName(p.change),true,v->{
                if(p.change==Task.FIX && s.writable)oneTime(p);
                else openTask(p.change.op);
            });
        }
        if(p.color && p.selected && p.synced && p.change==null && (wake || off))
            text(card,"长按已有其他用途。请先在系统设置中确认电源键操作。",14,AMBER,false,4);
        if(p.color && (off || pause)){
            LinearLayout controls=box(Color.WHITE,16,12);
            toggle(controls,"响应电源键长按","allowPress",!pause,
                "允许转接程序唤起默认助理","已暂停响应，辅助程序不会因此退出");
            text(controls,"这个开关不会启动或停止转接程序，也不会改变小布的按键设置。",14,GREY,false,6);
        }
        if(p.color)action("查看长按转接状态",p.change!=null,v->openTask("relay"));
        action(p.selected?"更换默认助理":"选择默认助理",!p.selected,v->chooseAssistant());
        if(p.honor){
            automatic(p);
            boolean enabled=Guard.alerts(this);
            action(enabled?"异常提醒 · 已允许":"异常提醒 · 未允许",false,v->launch(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName())));
        }
        action("查看应用信息",false,v->details());
    }
}
