package dev.assistkeep.guard;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import rikka.shizuku.Shizuku;

public final class SetupActivity extends Activity {
    private static final int INK=0xff14312e,GREEN=0xff00695b;
    private static final AtomicBoolean busy=new AtomicBoolean();
    private LinearLayout root;
    private TextView status;

    private CheckBox grant;
    private static final String MANAGER="moe.shizuku.privileged.api";
    private final Shizuku.OnRequestPermissionResultListener listener=(id,result)->{
        if(id==491 && !isDestroyed()){
            render();
            if(result==0)run("check",null);
            else status.setText("未授权。可在 Shizuku 的应用管理中重新允许。");
        }
    };
    private final Shizuku.OnBinderReceivedListener received=()->{if(!isDestroyed())render();};
    private final Shizuku.OnBinderDeadListener dead=()->{if(!isDestroyed())render();};
    private int dp(int n){return Math.round(getResources().getDisplayMetrics().density*n);}
    private TextView info(String text,int size,boolean title){
        TextView v=new TextView(this);v.setText(text);v.setTextSize(size);
        v.setTextColor(title?GREEN:INK);if(title)v.setTypeface(Typeface.DEFAULT_BOLD);
        v.setPadding(0,dp(10),0,dp(4));v.setLineSpacing(dp(2),1);root.addView(v);return v;
    }
    private void button(String label, boolean main, Runnable job){
        Button b=new Button(this);b.setText(label);b.setTextSize(16);b.setAllCaps(false);
        GradientDrawable bg=new GradientDrawable();bg.setCornerRadius(dp(13));
        bg.setColor(main?GREEN:0xffe3eeeb);b.setBackground(bg);b.setElevation(0);
        b.setTextColor(main?Color.WHITE:GREEN); b.setFilterTouchesWhenObscured(true);
        b.setOnClickListener(v->{if(!busy.get())job.run();});
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(50));lp.topMargin=dp(8);
        root.addView(b,lp);
    }
    @Override protected void onCreate(Bundle saved){
        super.onCreate(saved);
        ScrollView screen=new ScrollView(this);
        root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        screen.addView(root,new ScrollView.LayoutParams(-1,-2));
        screen.setOnApplyWindowInsetsListener((view,insets)->{
            Insets e=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            int x=Math.max(dp(20),(view.getWidth()-dp(540))/2);
            root.setPadding(x+e.left,e.top+dp(12),x+e.right,e.bottom+dp(24));return insets;
        });
        setContentView(screen);
        Shizuku.addRequestPermissionResultListener(listener);

        Shizuku.addBinderReceivedListenerSticky(received);
        Shizuku.addBinderDeadListener(dead);
    }
    @Override protected void onDestroy(){
        Shizuku.removeRequestPermissionResultListener(listener);
        Shizuku.removeBinderReceivedListener(received);
        Shizuku.removeBinderDeadListener(dead);
        super.onDestroy();
    }
    @Override protected void onResume(){super.onResume();render();}
    private String wirelessStatus(){
        try{
            int v=Settings.Global.getInt(getContentResolver(),"adb_wifi_enabled",-1);
            if(v==1)return "已开启";
            if(v==0)return "已关闭";
        }catch(RuntimeException ignored){}
        return "系统未提供状态";
    }
    private void authorize(){
        try{
            if(!Shizuku.pingBinder()){render();return;}
            if(Shizuku.checkSelfPermission()==0)run("check",null);
            else Shizuku.requestPermission(491);
        }catch(RuntimeException e){status.setText("请打开 Shizuku 检查服务和授权。");}
    }
    private void render(){
        root.removeAllViews();
        info("在手机上设置",25,true);
        Policy.Snapshot s=Guard.inspect(this);
        if(!Mobile.allowed(s)){status=info("当前系统暂不支持直接设置。",16,false);button("返回面板",false,this::finish);return;}
        boolean connected=false,allowed=false;
        try{
            connected=Shizuku.pingBinder();
            allowed=connected && Shizuku.checkSelfPermission()==0;
        }catch(RuntimeException ignored){}
        info("无线调试   ·   "+wirelessStatus(),15,false);
        info("Shizuku   ·   "+(connected?(allowed?"已授权":"正在运行，等待授权"):"未连接"),17,true);
        if(!connected){
            Intent launch=getPackageManager().getLaunchIntentForPackage(MANAGER);
            if(launch==null){
                info("请先安装官方 Shizuku，用 ADB 模式启动服务。也可以直接使用电脑工具。",15,false);
                button("查看 Shizuku 官网",true,()->{
                    try{startActivity(new Intent(Intent.ACTION_VIEW,android.net.Uri.parse("https://shizuku.rikka.app/zh-hans/")));}
                    catch(RuntimeException e){status.setText("请用浏览器访问 shizuku.rikka.app");}
                });
            }else{
                info("请到 Shizuku 启动服务，完成后回到这里。AssistKeep 只查看无线调试状态。",15,false);
                button("打开 Shizuku",true,()->{
                    try{startActivity(launch);}catch(RuntimeException e){status.setText("请从桌面打开 Shizuku。");}
                });
            }
            status=info("服务启动后，点下方按钮重新检查。",15,false);
            button("重新检查",false,this::render);
            button("返回面板",false,this::finish);return;
        }
        status=info(busy.get()?"正在处理…":allowed?"检查连接不会修改按键。":"授权后会自动检查连接，按键设置保持不变。",15,false);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        button(allowed?"检查连接":"授权 Shizuku",!allowed,this::authorize);
        if(!allowed){button("返回面板",false,this::finish);return;}
        info("当前助理 · "+(s.verified?s.label:"请先在系统设置中选择"),17,true);
        if(s.supported){
            info("启用后会停用当前用户的 YOYO，相关语音和翻译功能可能受影响。",14,false);
            if(!s.writable){
                grant=new CheckBox(this);grant.setFilterTouchesWhenObscured(true);
                grant.setText("同时授权开机和更新后修复助理设置");root.addView(grant);
            }
        }else info("会关闭小布按键并启动本机辅助程序。手机重启后需要重新启用。",14,false);
        button("启用长按唤醒",true,()->confirm(false));
        if(s.colorKey)button("停止并恢复原按键",false,()->confirm(true));
        button("返回面板",false,this::finish);
    }
    private void confirm(boolean stop){
        Policy.Snapshot s=Guard.inspect(this);
        if(!Mobile.allowed(s) || (!stop && !s.verified)){status.setText("请返回面板检查默认助理。");return;}
        boolean repair=s.supported && !s.writable && grant!=null && grant.isChecked();
        String op=stop?"stop":repair?"repair":"enable";
        String note=stop?"停止手机端启动的辅助程序，恢复之前的小布按键。":
            (s.supported?"停用 YOYO":"暂停小布按键并启动辅助程序")+"，长按电源键唤起 "+s.label+"。"+
            (repair?"同时授予写入系统安全设置权限。":"");
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle("确认按键设置").setMessage(note)
            .setNegativeButton("取消",null).setPositiveButton("确认",(v,i)->run(op,s.target)).show();
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setFilterTouchesWhenObscured(true);
    }

    private void run(String op,String target){
        work(()->{
            Policy.Snapshot s=Guard.inspect(this);
            if(!Mobile.allowed(s) || (!op.equals("check") && !op.equals("stop") &&
                (!s.verified || !s.target.equals(target))))return Mobile.message("CHANGED");
            String r=new ShizukuLink().run(this,op,target);
            if("HONOR".equals(r)){
                if(op.equals("repair"))Guard.prefs(this).edit().putBoolean("repair",true).apply();
                if(Guard.inspect(this).state()!=Policy.State.OK)return "已执行。请返回面板复查系统设置。";
            }
            return Mobile.message(r);
        });
    }
    private void work(Callable<String> task){
        if(!busy.compareAndSet(false,true))return;
        status.setText("正在处理…");
        new Thread(()->{
            FutureTask<String> f=new FutureTask<>(task);new Thread(f).start();
            String result;
            try{result=f.get(40,TimeUnit.SECONDS);}
            catch(Exception e){f.cancel(true);result="未确认结果。请确认 Shizuku 仍在运行且已授权，再回面板复查。";}
            busy.set(false);
            final String msg=result;
            runOnUiThread(()->{
                if(!isDestroyed()){status.setText(msg);Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
            });
        }).start();
    }
}
