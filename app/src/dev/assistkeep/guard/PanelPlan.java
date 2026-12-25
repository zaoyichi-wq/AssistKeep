package dev.assistkeep.guard;

import java.util.Objects;
import static dev.assistkeep.guard.Policy.*;

/** Map the visible state to the only actions that make sense on this device. */
final class PanelPlan {
    enum Task {
        DISABLE("disable","停用 YOYO 并设置长按"),
        FIX("fix","恢复长按设置"),
        GRANT("grant","授权并开启自动恢复"),
        START_ON("start_on","关闭小布按键唤醒并启动转接"),
        START_OFF("start_off","启动长按转接"),
        STOP("stop","停止转接并还原小布开关");
        final String op, label;
        Task(String op,String label){this.op=op;this.label=label;}
    }

    final Snapshot s;
    final boolean honor, color, selected, synced, hot, known;
    final Task change;
    PanelPlan(Snapshot s){
        this.s=s;
        honor=s.supported && s.family==null && s.systemYoyo && !s.unknown;
        color="OPPO".equals(s.family) && s.colorKey && !s.unknown;
        selected=s.verified && validTarget(s.target,s.selectedPackage);
        synced=selected && s.target.equals(s.voice);
        hot="5".equals(s.power) && (!honor || "none".equals(s.key));
        known=(s.key==null || "power".equals(s.key) || "none".equals(s.key))
            && (s.power==null || "4".equals(s.power) || "5".equals(s.power));
        if(honor && selected && known) {
            change=!s.disabled?Task.DISABLE:(!hot || !synced)?Task.FIX:null;
        }else if(color && synced && (s.power==null || hot)) {
            change="1".equals(s.oppoWake)?Task.START_ON:"0".equals(s.oppoWake)?Task.START_OFF:null;
        }else change=null;
    }
    boolean offerGrant(){return honor && !s.writable && s.state()==State.OK;}
    boolean permits(Task t){
        if(t==null)return false;
        if(t==Task.GRANT)return offerGrant();
        if(t==Task.STOP)return color;
        return t==change;
    }
    boolean stillValid(Task t, Snapshot now){
        if(!permits(t) || !new PanelPlan(now).permits(t))return false;
        if(t==Task.STOP)return Objects.equals(s.oppoWake,now.oppoWake);
        return Objects.equals(s.target,now.target) && Objects.equals(s.voice,now.voice)
            && Objects.equals(s.key,now.key) && Objects.equals(s.power,now.power)
            && Objects.equals(s.oppoWake,now.oppoWake) && s.disabled==now.disabled;
    }
    String actionName(Task task){
        if(task==Task.DISABLE && hot && synced)return "停用 YOYO 智能体";
        if(task==Task.FIX && hot && !synced)return "同步语音服务";
        return task.label;
    }
    String choice(){return honor && YO.equals(s.selectedPackage)?"YOYO":selected?s.label:s.target==null || s.target.isEmpty()?"未选择":"服务不可用";}
    String voice(){return synced?"与默认助理一致":s.voice==null || s.voice.isEmpty()?"未设置":
        !selected?"无法核对":honor && s.voice.startsWith(YO+"/")?"仍是 YOYO":"与默认助理不一致";}
    String power(){
        if(honor && "power".equals(s.key))return "厂商语音入口";
        if(hot)return "默认助理";
        if("1".equals(s.power))return "关机菜单";
        if("4".equals(s.power))return "语音入口";
        return s.power==null?"系统预设":"其他操作";
    }
    String changes(Task t){
        switch(t){
            case GRANT:
                return "授予 AssistKeep 写入系统安全设置的权限，并开启自动恢复。授权范围较广。现在不会改动按键或默认助理。";
            case STOP:
                return "结束本机辅助程序，把小布的电源键唤醒开关恢复到启动前的状态。默认助理不变。";
            case START_ON: case START_OFF:
                return (t==Task.START_ON?"关闭小布的电源键唤醒，保留小布应用。":"小布的电源键唤醒保持关闭。")
                    +"启动本机辅助程序，解锁后长按会打开 "+s.label+"。重启手机后需再次启动。";
            default:
                String first=t==Task.DISABLE?"停用当前用户的整个 YOYO 智能体。语音、翻译和部分 AI 键功能可能无法使用。":"";
                String keys=hot?"":"让电源键长按跟随默认助理。";
                String service=synced?"":"将语音服务同步到 "+s.label+"。";
                return first+keys+service+"默认助理仍是 "+s.label+"。";
        }
    }
}
