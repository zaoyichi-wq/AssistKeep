package dev.assistkeep.guard;
import static dev.assistkeep.guard.Policy.*;

public final class PolicyTest {
    static int count;
    static void ok(boolean b) {
        ++count;
        if (!b) throw new AssertionError("Case "+count);
    }
    static Snapshot sample(String pkg) {
        Snapshot s=new Snapshot();
        s.supported=s.systemYoyo=s.disabled=s.verified=s.writable=true;
        s.selectedPackage=pkg; s.target=pkg+"/"+pkg+".AssistantService";
        s.voice=s.target; s.key="none"; s.power="5";
        return s;
    }
    public static void main(String[] args) {
        ok(supports("HONOR","BKQ-AN10",37,true));
        ok(!supports("HONOR","BKQ-AN10",37,false));
        ok(!supports("HONOR","BKQ-AN10",38,true));
        ok(!supports("OTHER","BKQ-AN10",37,true));
        Snapshot a=sample("test.one"), b=sample("test.two");
        ok(a.state()==State.OK && b.state()==State.OK);
        b.voice=a.target;
        ok(b.state()==State.REPAIR);
        Snapshot again=sample("test.two"); again.voice=a.target;
        ok(b.samePlan(again));
        a.voice=YO+"/.Stale";
        ok(a.state()==State.REPAIR && !a.samePlan(b));
        b.writable=false;
        ok(b.state()==State.PERMISSION && !b.samePlan(again));
        b.disabled=false;
        ok(b.state()==State.ADB);
        b.target=null;
        ok(b.state()==State.SELECT);
        b.disabled=true; ok(b.state()==State.SELECT);
        b=sample(YO); ok(b.state()==State.SELECT);
        b=sample("test.two"); b.verified=false; ok(b.state()==State.SELECT);
        b=sample("test.two"); b.power="1"; ok(b.state()==State.CHECK);
        b.power=null; ok(b.state()==State.REPAIR);
        b.key="custom"; ok(b.state()==State.CHECK);
        b.systemYoyo=false; ok(b.state()==State.UNSUPPORTED);
        b.unknown=true; ok(b.state()==State.UNKNOWN);
        String p="test.two", t=p+"/example.Service";
        ok(compatible(t,p,t,true,true,BIND,true));
        ok(!compatible(t,p,t,false,true,BIND,true));
        ok(!compatible(t,p,t,true,false,BIND,true));
        ok(!compatible(t,p,t,true,true,"",true));
        ok(!compatible(t,p,t,true,true,BIND,false));
        ok(!compatible(t,p,t+"2",true,true,BIND,true));
        ok(!compatible(t,YO,t,true,true,BIND,true));
        ok(!compatible(t,"test.other",t,true,true,BIND,true));
        ok(colorKey("OPPO","PMX110",37));
        ok(!colorKey("OPPO","PMX110",36));
        ok(!colorKey("OPPO","PJZ110",37));
        ok(!colorKey("OnePlus","PMX110",37));
        Snapshot color=sample("test.first");
        color.family="OPPO"; color.colorKey=true; color.oppoWake="1";
        ok(!color.canShow(true) && color.state()==State.REVIEW);
        color.oppoWake="0"; color.power=null;
        ok(color.canShow(true) && !color.canShow(false));
        color.selectedPackage="test.second"; color.target="test.second/test.second.New";
        ok(!color.canShow(true));
        color.voice=color.target; ok(color.canShow(true));
        color.verified=false; ok(!color.canShow(true));
        color.verified=true; color.power="1"; ok(!color.canShow(true));
        color.power="5"; ok(color.canShow(true));
        color.unknown=true; ok(!color.canShow(true));
        color.unknown=false; color.oppoWake=null; ok(!color.canShow(true));
        color.oppoWake="0"; color.target=null; ok(!color.canShow(true));
        color.target=color.voice; color.colorKey=false; ok(!color.canShow(true));
        Snapshot h=sample("test.first");
        h.label="First";
        ok(new PanelPlan(h).change==null && !new PanelPlan(h).offerGrant());
        h.writable=false;
        ok(new PanelPlan(h).change==null && new PanelPlan(h).offerGrant());
        h.voice=null;
        PanelPlan fix=new PanelPlan(h);
        ok(fix.change==PanelPlan.Task.FIX && !fix.offerGrant());
        ok(!fix.changes(fix.change).contains("YOYO") && !fix.changes(fix.change).contains("小布"));
        Snapshot fresh=sample("test.first");
        fresh.voice=null;fresh.disabled=false;
        ok(!fix.stillValid(PanelPlan.Task.FIX,fresh));
        ok(new PanelPlan(fresh).change==PanelPlan.Task.DISABLE);
        fresh.verified=false;
        ok(new PanelPlan(fresh).change==null);
        fresh=sample("test.first");fresh.family="OPPO";fresh.label="First";
        fresh.colorKey=true;fresh.oppoWake="1";
        PanelPlan start=new PanelPlan(fresh);
        ok(!start.honor && start.change==PanelPlan.Task.START_ON);
        ok(!start.changes(start.change).contains("YOYO") && start.changes(start.change).contains("保留小布"));
        fresh.oppoWake="0";
        ok(new PanelPlan(fresh).change==PanelPlan.Task.START_OFF);
        fresh.verified=false;
        ok(new PanelPlan(fresh).change==null && new PanelPlan(fresh).permits(PanelPlan.Task.STOP));
        fresh.verified=true;fresh.colorKey=false;
        for(String maker:new String[]{"vivo","小米","OPPO"}){
            fresh.family=maker;
            PanelPlan onlyView=new PanelPlan(fresh);
            ok(onlyView.change==null && !onlyView.offerGrant() && !onlyView.permits(PanelPlan.Task.STOP));
        }
        System.out.println(count+" policy checks passed.");
    }
}
