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
        ok(b.state()==State.ADB);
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
        System.out.println(count+" policy checks passed.");
    }
}
