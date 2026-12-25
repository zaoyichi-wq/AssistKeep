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
import static dev.assistkeep.guard.PanelPlan.Task;

public final class SetupActivity extends Activity {
    private static final int INK=0xff14312e,GREEN=0xff00695b;
    private static final AtomicBoolean busy=new AtomicBoolean();
    private LinearLayout root;
    private TextView status;

    private String probe;
    private String message;
    private boolean completed;
    private boolean waiting;
    private String page;
    private static final String MANAGER="moe.shizuku.privileged.api";
    private final Shizuku.OnRequestPermissionResultListener listener=(id,result)->{
        if(id==491 && !isDestroyed()){
            probe=null;
            message=result==0?null:"未授权。可在 Shizuku 的应用管理中重新允许。";
            render();
        }
    };
    private final Shizuku.OnBinderReceivedListener received=()->{if(!isDestroyed()){probe=null;render();}};
    private final Shizuku.OnBinderDeadListener dead=()->{if(!isDestroyed()){probe=null;render();}};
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
        b.setPadding(dp(12),dp(10),dp(12),dp(10));b.setMinHeight(dp(50));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(8);
        root.addView(b,lp);
    }
    @Override protected void onCreate(Bundle saved){
        super.onCreate(saved);
        page=getIntent().getStringExtra("page");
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
    @Override protected void onResume(){super.onResume();probe=null;render();}
    private String wirelessStatus(){
        try{
            int v=Settings.Global.getInt(getContentResolver(),"adb_wifi_enabled",-1);
            if(v==1)return "已开启";
            if(v==0)return "已关闭";
        }catch(RuntimeException ignored){}
        return "系统未提供状态";
    }

    private void authorize(){
        try{ Shizuku.requestPermission(491); }
        catch(RuntimeException e){status.setText("请打开 Shizuku 检查服务和授权。");}
    }
    private void back(){button("返回查看按键设置",false,this::finish);}
    private void render(){
        root.removeAllViews();
        PanelPlan plan=new PanelPlan(Guard.inspect(this));
        boolean relay=plan.color && "relay".equals(page);
        Task t="grant".equals(page)?Task.GRANT:plan.change;
        if(completed){
            info("操作完成",24,true);
            info(message,16,false);
            back();return;
        }
        if(!relay && (!plan.honor || !plan.permits(t) || !t.op.equals(page))){
            info("当前设置已变化",22,true);
            info("请返回查看现在的助理和按键状态。",16,false);
            back();return;
        }
        info(relay?"长按转接":plan.actionName(t),23,true);
        if(relay)info("小布应用会保留。转接程序只在解锁后响应长按，重启后需重新启动。",15,false);
        else info(plan.changes(t),16,false);
        if(t==Task.GRANT)info("只在开机或 AssistKeep 更新后检查。发现变化时，尝试恢复长按和语音服务，不会停用 YOYO。",15,false);
        status=info(message==null?"":message,15,true);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        if(waiting){status.setText("正在处理…");return;}
        boolean connected=false,allowed=false;
        try{
            connected=Shizuku.pingBinder();
            allowed=connected && Shizuku.checkSelfPermission()==0;
        }catch(RuntimeException ignored){}
        if(!connected || !allowed){
            info(relay?"需要 Shizuku 才能查看转接程序是否在运行。":"这项操作需要 Shizuku 授权。授权后仍需你确认才会修改设置。",15,false);
            if(connected){
                button("授权 Shizuku",true,this::authorize);
            }else{
                Intent launch=getPackageManager().getLaunchIntentForPackage(MANAGER);
                info("无线调试 · "+wirelessStatus(),14,false);
                info(launch==null?"请先安装 Shizuku 并启动 ADB 模式。":"请在 Shizuku 启动 ADB 服务，然后回到这里。",15,false);
                button(launch==null?"查看 Shizuku 官网":"打开 Shizuku",true,()->{
                    try{startActivity(launch==null?new Intent(Intent.ACTION_VIEW,android.net.Uri.parse("https://shizuku.rikka.app/zh-hans/")):launch);}
                    catch(RuntimeException e){status.setText("请在浏览器访问 shizuku.rikka.app");}
                });
            }
            back();return;
        }
        if(probe==null){
            status.setText(relay?"正在读取转接状态…":"正在核对 Shizuku 权限…");
            work(()->new ShizukuLink().run(this,relay?"status":"check",null),true);
            return;
        }
        if(relay)relayActions(plan);
        else if("READY".equals(probe)){
            if(message==null)status.setText("Shizuku 已连接。请确认以上变动。");
            button(plan.actionName(t),true,()->{
                if(plan.stillValid(t,Guard.inspect(this)))work(()->execute(plan,t),false);
                else render();
            });
        }else info(Mobile.message(probe),15,false);
        back();
    }
    private void relayActions(PanelPlan plan){
        boolean running="RUNNING".equals(probe), saved="SAVED".equals(probe);
        boolean paused=!Guard.prefs(this).getBoolean("allowPress",true);
        if("DESKTOP".equals(probe)){
            info("转接由电脑工具启动。请用原电脑工具停止并还原小布开关。",16,true);return;
        }
        if(!running && !saved && !"IDLE".equals(probe)){
            info(Mobile.message(probe),16,false);return;
        }
        info(running?"转接程序正在运行":saved?"转接已停止，原开关设置仍有备份":"转接程序未启动",17,true);
        if(running && !"0".equals(plan.s.oppoWake))
            info("小布可能再次接管按键。请停止转接并还原开关，再重新选择。",15,false);
        if(paused)info("长按响应已暂停。请返回面板，打开「响应电源键长按」。",15,false);
        if(!plan.selected || !plan.synced)
            info("请先在系统里选择可用的默认助理，并确认语音服务与它一致。",15,false);
        else if(!running && plan.change==null)
            info("无法确认当前按键用途，已保留原设置。",15,false);
        else if(!running && !paused){
            Task action=plan.change;
            info(plan.changes(action),15,false);
            button(action.label,true,()->work(()->execute(plan,action),false));
        }
        if(running || saved)button(saved?"还原小布按键开关":Task.STOP.label,false,()->confirmStop(plan));
    }
    private void confirmStop(PanelPlan plan){
        Task task=Task.STOP;
        if(!plan.stillValid(task,Guard.inspect(this))){render();return;}
        boolean saved="SAVED".equals(probe);
        String title=saved?"还原小布按键开关":task.label;
        String body=saved?"将小布的电源键唤醒恢复为启动转接前的状态。默认助理不变。":plan.changes(task);
        AlertDialog d=new AlertDialog.Builder(this).setTitle(title).setMessage(body)
            .setNegativeButton("取消",null).setPositiveButton(saved?"还原开关":"停止并还原",
                (v,i)->work(()->execute(plan,task),false)).show();
        d.getButton(AlertDialog.BUTTON_POSITIVE).setFilterTouchesWhenObscured(true);
    }
    private String execute(PanelPlan plan,Task task) throws Exception {
        if(!plan.stillValid(task,Guard.inspect(this)))return "CHANGED";
        String result=new ShizukuLink().run(this,task.op,plan.s.target);
        if("GRANTED".equals(result)){
            if(!Guard.writable(this))return "DENIED";
            Guard.prefs(this).edit().putBoolean("repair",true).apply();
        }
        if("HONOR".equals(result)){
            if(Guard.inspect(this).state()!=Policy.State.OK)return "CHANGED";
            if(task==Task.DISABLE)return "DISABLED";
        }
        return result;
    }
    private void work(Callable<String> task,boolean reading){
        if(!busy.compareAndSet(false,true)){
            status.setText("上一次操作还在进行，请稍后再查看。");back();return;
        }
        waiting=true;
        if(!reading)render();
        new Thread(()->{
            FutureTask<String> f=new FutureTask<>(task);
            new Thread(f).start();
            String result;
            try{result=f.get(40,TimeUnit.SECONDS);}
            catch(Exception e){f.cancel(true);result="ERROR";}
            busy.set(false);
            final String r=result;
            runOnUiThread(()->{
                if(isDestroyed())return;
                waiting=false;
                if(reading)probe=r;
                else {
                    completed=true;
                    message=Mobile.message(r);
                    if(!r.matches("GRANTED|HONOR|DISABLED|OPPO|STOPPED")){
                        Toast.makeText(this,message,Toast.LENGTH_LONG).show();
                        completed=false;probe=null;
                        if("CHANGED".equals(r)){finish();return;}
                    }
                }
                render();
            });
        }).start();
    }
}
