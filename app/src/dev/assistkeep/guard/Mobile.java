package dev.assistkeep.guard;

import java.io.*;
import java.nio.charset.StandardCharsets;

final class Mobile {
    static boolean allowed(Policy.Snapshot s) {
        return !s.unknown && ((s.supported && s.systemYoyo) || s.colorKey);
    }
    static String script(String op,String target) {
        if (!op.matches("check|status|disable|fix|grant|start_on|start_off|stop")) throw new IllegalArgumentException();
        if (op.equals("check") || op.equals("status") || op.equals("stop")) target="-";
        else if (target==null || !target.matches("[a-zA-Z0-9_.]+/[a-zA-Z0-9_.$]+")
                || target.startsWith(Policy.YO+"/")) throw new IllegalArgumentException();
        return "set -- "+op+" '"+target+"'\n"+MobileScript.BODY+"\nexit 1\n";
    }
    static String read(InputStream input) throws IOException {
        BufferedReader b=new BufferedReader(new InputStreamReader(input,StandardCharsets.UTF_8));
        String line;
        while ((line=b.readLine())!=null) {
            if(line.matches("AK_RESULT_[A-Z]+")) return line.substring(10);
        }
        throw new EOFException();
    }
    static String message(String result) {
        switch(result){
            case "GRANTED":return "已开启自动恢复，当前按键设置不变。";
            case "BUSY":return "转接程序正在启动或退出，请稍后再查看。";
            case "READY": return "已连接。按键设置没有变化。";
            case "DISABLED":return "YOYO 已停用。长按电源键会使用你当前的默认助理。";
            case "HONOR": return "已恢复长按设置。";
            case "OPPO": return "转接已启动。解锁后长按试一下。";
            case "STOPPED":return "已停止辅助程序，并恢复原来的小布按键设置。";
            case "OTHER":return "请先用原来的工具停止辅助程序，再试一次。";
            case "CHANGED":return "助理或按键设置有变化，操作已中止。请返回查看最新状态。";
            case "DEVICE":return "当前系统版本暂不支持手机端修改。";
            case "FAILED":return "未能启动，已恢复小布按键。";
            case "DENIED":return "系统未允许操作。请返回面板检查当前状态。";
            default:return "未能确认结果，请查看 Shizuku 是否仍在运行。";
        }
    }
}
