#!/usr/bin/env python3
"""AssistKeep ADB companion. No provider default, no persistent process or remote API."""
import argparse
import dataclasses
import os
import re
import shlex
import subprocess
import sys
import time

YO = "com.hihonor.magicvoice"
PANEL = "dev.assistkeep.guard/.StatusActivity"
ROLE = "android.app.role.ASSISTANT"
ACTION = "android.service.voice.VoiceInteractionService"
BIND = "android.permission.BIND_VOICE_INTERACTION"
PACKAGE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+")
CLASS = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)+")
KEY = "invoke_hivoice_keypress_type"
POWER = "power_button_long_press"
VOICE = "voice_interaction_service"
ALLOWED = {("secure", KEY): "none", ("global", POWER): "5"}


class Stop(RuntimeError):
    """A precondition was not met. Never choose a provider as a fallback."""


def normalize(value):
    if value.count("/") != 1:
        return ""
    pkg, name = value.split("/")
    if name.startswith("."):
        name = pkg + name
    if not PACKAGE.fullmatch(pkg) or not CLASS.fullmatch(name):
        return ""
    return pkg + "/" + name


def service_list(dump):
    """Parse only the ServiceInfo fields, never the other services or app class."""
    found = set()
    for block in re.split(r"(?m)^\s*ServiceInfo:\s*$", dump)[1:]:
        part = block.split("ApplicationInfo:", 1)[0]
        values = dict(re.findall(r"(?:^|\s)(name|packageName|enabled|exported|permission)=(\S+)", part))
        pkg = values.get("packageName", "")
        full = normalize(pkg + "/" + values.get("name", ""))
        if (full and pkg != YO and values.get("permission") == BIND
                and values.get("enabled") == values.get("exported") == "true"):
            found.add(full)
    return found


@dataclasses.dataclass(frozen=True)
class Device:
    brand: str
    model: str
    sdk: str
    user: str
    system_yoyo: bool
    enabled: str

    def hardware(self):
        return (self.brand.upper() == "HONOR" and self.model == "BKQ-AN10" and
                self.user == "0" and self.system_yoyo and self.sdk.isdigit() and
                int(self.sdk) >= 37 and self.enabled in ("0","1","3"))


@dataclasses.dataclass(frozen=True)
class Choice:
    role: str
    selected: str
    target: str
    voice: str
    key: str
    power: str

    def known_keys(self):
        return self.key in ("power","none","null") and self.power in ("4","5","null")


class Bridge:
    def __init__(self, adb="adb", serial=None, port=None):
        self.base=[adb]
        if port:
            self.base += ["-P", str(port)]
        if not serial:
            lines=self.adb("devices").splitlines()
            devices=[l.split()[0] for l in lines if len(l.split())==2 and l.split()[1]=="device"]
            if len(devices)!=1:
                raise Stop("需要恰好一个已授权的 ADB 连接。多连接时用 -s 明确选择。")
            serial=devices[0]
        if not serial or serial.startswith("-") or any(c.isspace() for c in serial):
            raise Stop("设备参数无效。")
        self.base += ["-s",serial]
        self.identity=self.shell("getprop ro.serialno")
        if not self.identity or self.identity=="unknown":
            raise Stop("无法核对连接的设备。")

    def adb(self,*args):
        p=subprocess.run(self.base+list(args),capture_output=True,text=True,timeout=20)
        if p.returncode:
            raise Stop("ADB 操作失败。检查连接、设备授权与系统权限。")
        return p.stdout.strip()

    def shell(self,cmd):
        out=self.adb("shell",cmd)
        if re.search(r"(?im)^(?:error:|unknown command|exception occurred|securityexception|permission denial)",out):
            raise Stop("系统拒绝命令或接口已变化，请停止写入并检查版本。")
        return out

    def device(self):
        props=self.shell("getprop ro.serialno; getprop ro.product.manufacturer; getprop ro.product.model; "
                         "getprop ro.build.version.sdk; am get-current-user").splitlines()
        if len(props)!=5 or props[0]!=self.identity:
            raise Stop("连接或设备身份发生变化。")
        system=self.shell("pm list packages -s --user 0 "+YO).splitlines()
        state=self.shell("dumpsys package "+YO+" | grep 'User 0:' | head -1")
        match=re.search(r"\benabled=(\d+)\b",state)
        enabled=match.group(1) if match and "installed=true" in state else "?"
        return Device(*props[1:],"package:"+YO in system,enabled)

    def services(self,pkg=None):
        if pkg and not PACKAGE.fullmatch(pkg):
            return set()
        arg=(" -p "+pkg) if pkg else ""
        return service_list(self.shell("cmd package query-services --user 0 -a "+ACTION+arg))

    def choice(self):
        # Empty and multiple holders are deliberately distinct from the last valid choice.
        role=self.shell("cmd role get-role-holders --user 0 "+ROLE)
        raw=self.shell("settings --user 0 get secure assistant")
        selected=normalize(raw)
        target=""
        if (PACKAGE.fullmatch(role) and role!=YO and selected.startswith(role+"/")
                and selected in self.services(role)):
            target=selected
        vals=self.shell("settings --user 0 get secure "+VOICE+"; settings --user 0 get secure "+KEY+
                        "; settings get global "+POWER+"; echo END").splitlines()
        if len(vals)==3 and vals[-1]=="END":
            vals.insert(0,"")
        if len(vals)!=4 or vals[-1]!="END":
            raise Stop("无法解析系统设置。")
        return Choice(role,selected,target,normalize(vals[0]) or vals[0],vals[1],vals[2])

    def runtime(self):
        out=self.shell("dumpsys voiceinteraction | grep -E 'mComponent=|mBound=' | head -2; "
                       "dumpsys window policy | grep 'mLongPressOnPowerBehavior='")
        m=re.search(r"mComponent=(\S+)",out)
        return (normalize(m.group(1)) if m else "",
                "mBound=true" in out,"mLongPressOnPowerBehavior=LONG_PRESS_POWER_ASSISTANT" in out)

    def stop_yoyo(self):
        d=self.device()
        if not d.hardware():
            raise Stop("未验证的机型、用户或系统包状态，仅检查。")
        if d.enabled=="3":
            return False
        self.shell("pm disable-user --user 0 "+YO)
        time.sleep(0.8)
        if dataclasses.replace(d,enabled="3")!=self.device():
            raise Stop("没有确认 YOYO 已由当前用户停用，停止后续修改。")
        return True

    def write_setting(self,ns,key,value,choice):
        if (ns,key)==("secure",VOICE):
            if not choice.target or value!=choice.target or normalize(value)!=value:
                raise Stop("不能写入未由系统选中的组件。")
        elif ALLOWED.get((ns,key))!=value:
            raise Stop("这不是允许修改的设置。")
        d=self.device()
        if not d.hardware() or d.sdk!="37" or d.enabled!="3" or self.choice()!=choice:
            raise Stop("用户、选择或设置发生变化，已保留新选择。请重新检查。")
        self.shell(shlex.join(["settings","--user","0","put",ns,key,value]))

    def repair(self):
        # Disabling YOYO is the user's separate explicit request, even if no role is selected.
        self.stop_yoyo()
        if self.device().sdk!="37":
            raise Stop("已确认 YOYO 停用。Android 主版本变化，未写入助理设置。")
        c=self.choice()
        if not c.target:
            raise Stop("YOYO 已停用。未选兼容服务或角色不一致，保留当前选择，不改助理设置。")
        if not c.known_keys():
            raise Stop("YOYO 已停用。按键值与已验证范围不同，不覆盖。")
        for ns,key,field,value in [("secure",KEY,"key","none"),("global",POWER,"power","5"),
                                   ("secure",VOICE,"voice",c.target)]:
            if getattr(c,field)!=value:
                self.write_setting(ns,key,value,c)
                c=dataclasses.replace(c,**{field:value})
        time.sleep(0.7)
        if self.choice()!=c:
            raise Stop("检测到设置变化，未重试。请检查当前默认助理。")
        return self.report()

    def report(self):
        d=self.device()
        print(f"{d.brand} {d.model} · API {d.sdk} · 用户 {d.user}")
        print("YOYO　"+({"0":"系统默认","1":"已启用","3":"已由用户停用"}.get(d.enabled,"未知")))
        if not d.hardware():
            print("无法确认支持当前设备，未执行修复。")
            return False
        c=self.choice()
        actual,bound,power=self.runtime()
        print("默认数字助理　"+(c.role if PACKAGE.fullmatch(c.role) else "未选或无法确认"))
        print("选中的兼容服务　"+(c.target or "未确认"))
        print("实际绑定　"+(actual if bound and actual else "未绑定或无法确认"))
        print("长按电源键　"+("默认助理" if power else "其他策略或未知"))
        ok=(d.sdk=="37" and d.enabled=="3" and c.target and actual==c.voice==c.target
            and c.power=="5" and c.key=="none" and bound and power)
        print("配置与系统绑定一致。" if ok else "请复查。不会自动选定其他助理。")
        return bool(ok)


def main():
    p=argparse.ArgumentParser(description="检查荣耀长按电源键与系统数字助理的绑定")
    p.add_argument("-s","--serial",help="设备标识，多个连接时必填")
    p.add_argument("--adb",default=os.environ.get("ADB","adb"))
    p.add_argument("--port",type=int,help="本机 ADB 服务端口")
    p.add_argument("action",nargs="?",default="check",choices=("check","list","disable-yoyo","repair","panel"))
    p.add_argument("--apply",action="store_true",help="确认只对主用户停用 YOYO；repair 还会同步按键与当前默认助理")
    args=p.parse_args()
    if args.action in ("disable-yoyo","repair") and not args.apply:
        p.error("写入需 --apply。YOYO 相关语音、AI 键和翻译功能可能不可用。")
    b=Bridge(args.adb,args.serial,args.port)
    if args.action=="list":
        print("\n".join(sorted(b.services())) or "没有可确认的服务。")
    elif args.action=="disable-yoyo":
        b.stop_yoyo()
        print("已确认仅对主用户停用 YOYO。未写入助理选择。")
    elif args.action=="repair":
        return 0 if b.repair() else 2
    elif args.action=="panel":
        if b.device().user!="0":
            raise Stop("请切回主用户。")
        b.shell("am start -W --user 0 -n "+PANEL)
    else:
        return 0 if b.report() else 2
    return 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (Stop,OSError,subprocess.TimeoutExpired,KeyboardInterrupt) as e:
        print("已中止。",str(e) if isinstance(e,Stop) else "请检查 ADB 路径和设备连接。",file=sys.stderr)
        sys.exit(1)
