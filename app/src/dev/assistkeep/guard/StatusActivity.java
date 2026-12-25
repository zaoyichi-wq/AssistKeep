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
        b.setLayoutParams(new LinearLayout.LayoutParams(-2,-2));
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
            boolean match=s.verified && s.target.equals(s.voice);
            row(card,"语音服务配置",match?"与选择一致":"未确认",match);
            boolean hot="5".equals(s.power);
            row(card,"系统长按设置",hot?"默认助理":"1".equals(s.power)?"电源菜单":
                "4".equals(s.power)?"语音入口":"未确认",hot);
            LinearLayout guide=box(Color.WHITE,16,14);
            text(guide,s.family+"  ·  只读检查",16,GREEN,true,0);
            String help="小米".equals(s.family)?"在「更多设置」查找「快捷手势」。若只能选小爱或指定搜索，不能据此确认会跟随默认助理。":
                "OPPO".equals(s.family)?"在设置中搜索「长按电源键」和「小布唤醒」。部分国行版本会直接唤起小布。":
                "搜索「按键唤醒」和「长按电源键」，检查蓝心小V 或 Jovi 的专属设置。注意区分独立 AI 键。";
            text(guide,help,15,INK,false,8);
            text(guide,"不需要额外授权。此面板不改变设置或停用任何应用。",14,GREY,false,8);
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
        text(root,"ASSISTKEEP     /     1.1.0",12,GREEN,true,0).setLetterSpacing(.11f);
        text(root,"长按电源键",28,INK,true,7);
        LinearLayout summary=box(ok?0xffd9f3e8:0xffffeed5,18,18);
        text(summary,Guard.label(state),21,ok?GREEN:AMBER,true,0);
        text(summary,Guard.advice(state),15,INK,false,7);
        LinearLayout card=box(Color.WHITE,16,14);
        if(!s.supported) {
            diagnostics(s,card);
            return;
        }
        row(card,"YOYO 智能体",s.disabled?"已停用":s.unknown||!s.systemYoyo?unknown:"未由用户停用",s.disabled);
        row(card,"默认数字助理",s.verified?s.label:unknown,s.verified);
        boolean matched=s.verified && s.target.equals(s.voice);
        row(card,"语音服务配置",matched?s.label:s.voice!=null && s.voice.startsWith(Policy.YO+"/")?"YOYO":unknown,matched);
        boolean hot="5".equals(s.power)&&"none".equals(s.key);
        row(card,"电源键长按",hot?"默认助理":unknown,hot);
        row(card,"异常通知",Guard.alerts(this)?"已允许":"未允许",Guard.alerts(this));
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
        text(setup,w?"开机和本工具更新后检查。仅当 YOYO 已停用、当前助理服务通过校验且配置兼容时，才恢复按键和语音服务设置。":"当前仅检查。写入设置需通过 ADB 单独授权。",14,GREY,false,4);
        text(setup,"本工具不能自行停用其他应用。关闭上方开关不会撤销 ADB 授权。",13,GREY,false,7);
        if(prefs.contains("when")){
            String last=DateFormat.getDateTimeInstance(DateFormat.SHORT,DateFormat.SHORT).format(new Date(prefs.getLong("when",0)));
            text(root,last+"   "+prefs.getString("last",""),12,GREY,false,12);
        }
        action(state==Policy.State.REPAIR?"检查并修复设置":"重新检查",true,v->{
            Policy.Snapshot result=Guard.run(this,"手动",state==Policy.State.REPAIR);
            render();
            Toast.makeText(this,Guard.label(result.state()),Toast.LENGTH_SHORT).show();
        });
        if(state==Policy.State.SELECT) action("选择系统数字助理",false,v->chooseAssistant());
        if(!Guard.alerts(this)) action("管理异常通知",false,v->launch(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
            .putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName())));
        action("应用信息与卸载",false,v->details());
    }
}
