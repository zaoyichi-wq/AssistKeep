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
import java.text.DateFormat;
import java.util.Date;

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
    private void setupButton(){
        action("在手机上设置",true,v->launch(new Intent(this,SetupActivity.class)));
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
    private void diagnostics(Policy.Snapshot s,LinearLayout card) {
        if(s.family!=null) {
            row(card,"默认数字助理",s.verified?s.label:"未确认",s.verified);
            boolean hot="5".equals(s.power);
            boolean color="OPPO".equals(s.family) && (s.colorKey || s.oppoWake!=null);
            row(card,color?"Android 长按设置":"电源键长按",hot?"默认助理":"1".equals(s.power)?"电源菜单":
                "4".equals(s.power)?"语音入口":color && s.power==null?"系统预设":"未确认",hot && !color);
            if(color) row(card,"小布电源键唤醒","1".equals(s.oppoWake)?"已开启":
                "0".equals(s.oppoWake)?"已关闭":"未确认","0".equals(s.oppoWake));
            boolean match=s.verified && s.target.equals(s.voice);
            row(card,"语音服务",match?"与选择一致":"未确认",match);
            LinearLayout guide=box(Color.WHITE,16,14);
            text(guide,s.colorKey?"让长按跟随默认助理":"长按打开了别的应用？",16,GREEN,true,0);
            String help="小米".equals(s.family)?"打开「更多设置 → 快捷手势」，看看电源键有没有单独指定应用。":
                color?"ColorOS 可以单独把电源键交给小布。只关掉小布唤醒，长按可能没反应。":
                "OPPO".equals(s.family)?"在设置里搜索「长按电源键」或「小布唤醒」，看看按键指向了谁。":
                "在设置里搜索「按键唤醒」，查看电源键的快捷操作。";
            text(guide,help,15,INK,false,8);
            if(s.colorKey) {
                text(guide,"点「在手机上设置」启动或停止辅助程序。重启后需重新启用。",14,GREY,false,8);
                Switch toggle=new Switch(this);
                toggle.setText("允许长按唤起助理"); toggle.setTextSize(16); toggle.setTextColor(INK);
                toggle.setMinHeight(dp(52)); toggle.setFilterTouchesWhenObscured(true);
                toggle.setChecked(Guard.prefs(this).getBoolean("allowPress",true));
                toggle.setOnCheckedChangeListener((v,on)->{
                    Guard.prefs(this).edit().putBoolean("allowPress",on).apply();
                    render();
                });
                guide.addView(toggle,new LinearLayout.LayoutParams(-1,-2));
                text(guide,"这个开关只控制面板是否响应，不负责启动或停止辅助程序。",13,GREY,false,3);
            } else text(guide,"此面板只查看设置。需要调整时可以连接电脑。",14,GREY,false,8);
            if(s.colorKey) setupButton();
            action("选择系统数字助理",true,v->chooseAssistant());
            action("打开系统设置",false,v->launch(new Intent(Settings.ACTION_SETTINGS)));
            action("重新检查",false,v->render());
        } else {
            text(card,"当前机型、用户或系统版本不在支持范围内。",15,INK,false,0);
            action("重新检查",true,v->render());
        }
        action("应用信息与卸载",false,v->details());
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
    private void render(){
        root.removeAllViews();
        Policy.Snapshot s=Guard.inspect(this);
        Policy.State state=s.state();
        boolean ok=state==Policy.State.OK;
        String unknown="未确认";
        text(root,"ASSISTKEEP     /     1.3.0",12,GREEN,true,0).setLetterSpacing(.11f);
        text(root,"长按电源键",28,INK,true,7);
        LinearLayout summary=box(ok?0xffd9f3e8:0xffffeed5,18,18);
        String title=Guard.label(state), note=Guard.advice(state);
        if(s.colorKey && state==Policy.State.REVIEW && s.target.equals(s.voice)) {
            if("1".equals(s.oppoWake)) {
                title="长按唤醒小布";
                note="当前按键由小布接管。换默认助理不会改变这个开关。";
            } else if("0".equals(s.oppoWake)) {
                boolean allowed=Guard.prefs(this).getBoolean("allowPress",true);
                title=allowed?"小布按键已关闭":"已暂停长按唤醒";
                note=allowed?"请解锁后长按试一下。没反应时，请检查辅助程序是否在运行。":
                    "重新打开下方开关即可允许响应。切换默认助理无需重装。";
            }
        }
        text(summary,title,21,ok?GREEN:AMBER,true,0);
        text(summary,note,15,INK,false,7);
        LinearLayout card=box(Color.WHITE,16,14);
        if(!s.supported) {
            diagnostics(s,card);
            return;
        }
        row(card,"默认数字助理",s.verified?s.label:unknown,s.verified);
        boolean hot="5".equals(s.power)&&"none".equals(s.key);
        row(card,"电源键长按",hot?"默认助理":unknown,hot);
        boolean matched=s.verified && s.target.equals(s.voice);
        row(card,"语音服务",matched?"与选择一致":s.voice!=null && s.voice.startsWith(Policy.YO+"/")?"YOYO":unknown,matched);
        row(card,"YOYO 智能体",s.disabled?"已停用":s.unknown||!s.systemYoyo?unknown:"未由用户停用",s.disabled);
        row(card,"异常通知",Guard.alerts(this)?"已允许":"未允许",Guard.alerts(this));
        setupButton();
        SharedPreferences prefs=Guard.prefs(this);
        boolean w=s.writable;
        LinearLayout setup=box(Color.WHITE,16,14);
        Switch toggle=new Switch(this);
        toggle.setText("允许修复助理设置"); toggle.setTextSize(16); toggle.setTextColor(INK);
        toggle.setChecked(Guard.auto(this)&&w); toggle.setEnabled(w);
        toggle.setMinHeight(dp(48)); toggle.setFilterTouchesWhenObscured(true);
        toggle.setOnCheckedChangeListener((v,value)->{
            prefs.edit().putBoolean("repair",value).apply();
            Toast.makeText(this,value?"已开启设置修复":"仅检查并提醒",Toast.LENGTH_SHORT).show();
        });
        setup.addView(toggle,new LinearLayout.LayoutParams(-1,-2));
        text(setup,w?"开启后，开机或面板更新时会检查并尝试恢复长按设置。":"目前只检查设置。如需自动修复，请点「在手机上设置」进行授权。",14,GREY,false,4);
        if (w) text(setup,"自动修复不会停用其他应用。关闭开关后，已授予的权限仍会保留。",13,GREY,false,7);
        if(prefs.contains("when")){
            String last=DateFormat.getDateTimeInstance(DateFormat.SHORT,DateFormat.SHORT).format(new Date(prefs.getLong("when",0)));
            text(root,last+"   "+prefs.getString("last",""),12,GREY,false,12);
        }
        action(state==Policy.State.REPAIR?"检查并修复设置":"重新检查",true,v->{
            Policy.Snapshot result=Guard.run(this,"手动",state==Policy.State.REPAIR);
            render();
            Toast.makeText(this,Guard.label(result.state()),Toast.LENGTH_SHORT).show();
        });
        action("选择系统数字助理",false,v->chooseAssistant());
        if(!Guard.alerts(this)) action("管理异常通知",false,v->launch(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
            .putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName())));
        action("应用信息与卸载",false,v->details());
    }
}
