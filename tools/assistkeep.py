#!/usr/bin/env python3
"""AssistKeep ADB companion. No provider default, no persistent process or remote API."""
import argparse
import dataclasses
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

YO = "com.hihonor.magicvoice"
PANEL = "dev.assistkeep.guard/.StatusActivity"
ROLE = "android.app.role.ASSISTANT"
ACTION = "android.service.voice.VoiceInteractionService"
BIND = "android.permission.BIND_VOICE_INTERACTION"
PACKAGE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+")
CLASS = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)+")
KEY = "invoke_hivoice_keypress_type"
OPPO_WAKE = "speech_assist_power_wakeup"
OPPO_APP = "com.heytap.speechassist"
HELPER = "/data/local/tmp/assistkeep-coloros"
PRESS = "dev.assistkeep.guard/.LongPressActivity"
OPPO_BACKUP = "../assistkeep-oppo.json"
POWER = "power_button_long_press"
VOICE = "voice_interaction_service"
ALLOWED = {("secure", KEY): "none", ("global", POWER): "5"}
BRANDS = {"xiaomi":"Xiaomi", "redmi":"Xiaomi", "poco":"Xiaomi", "oppo":"OPPO",
          "vivo":"vivo", "iqoo":"vivo"}
GUIDES = {
    "Xiaomi":"在「更多设置 → 快捷手势」检查长按电源键是否绑定小爱或指定搜索。只选系统数字助理入口。",
    "OPPO":"ColorOS 的小布唤醒和 Android 默认助理是两个设置。",
    "vivo":"在设置中搜索「按键唤醒」和「长按电源键」。区分蓝心小V / Jovi 的专属入口与系统助理。"
}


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

    @property
    def family(self):
        return BRANDS.get(self.brand.lower())

    def trial_device(self):
        return (bool(self.family) and self.user=="0" and self.sdk.isdigit()
                and 33<=int(self.sdk)<=37 and bool(self.model)
                and not (self.family=="OPPO" and self.model.upper()=="PJZ110"))

    def color_key(self):
        return (self.brand=="OPPO" and self.model=="PMX110" and self.sdk=="37" and self.user=="0")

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


def dump_holder(dump):
    """Old Android shells may expose role holders only in a per-user text dump."""
    groups=re.split(r"(?m)^\s*user_id=(\d+)\s*$",dump)
    users=[body for uid,body in zip(groups[1::2],groups[2::2]) if uid=="0"]
    if len(users)!=1:
        return ""
    roles=re.split(r"(?m)^\s*name=(\S+)\s*$",users[0])
    blocks=[body for name,body in zip(roles[1::2],roles[2::2]) if name==ROLE]
    if len(blocks)!=1:
        return ""
    holders=re.findall(r"(?m)^[ \t]*holders?=([^\n]*)$",blocks[0])
    if len(holders)!=1:
        return ""
    pkg=holders[0].strip()
    if pkg.startswith("[") and pkg.endswith("]"):
        pkg=pkg[1:-1]
    return pkg if PACKAGE.fullmatch(pkg) else ""


def field(output,name):
    matches=re.findall(r"(?:^|\s)"+re.escape(name)+r"=([^\s,]+)",output)
    return matches[0] if len(matches)==1 else ""


@dataclasses.dataclass(frozen=True)
class Probe:
    device: Device
    choice: Choice
    bound: bool
    policy: str
    menu: bool
    shortcut: str
    shown: bool

    def can_relay(self):
        return (self.device.color_key() and self.shortcut in ("xiaobu","xiaobu-off")
                and self.bound and not self.shown and bool(self.choice.target)
                and self.choice.power in ("5","null") and self.policy=="assistant")

    def configured(self):
        return (self.bound and self.choice.power=="5" and self.policy=="assistant"
                and self.shortcut in ("absent","n/a") and self.device.trial_device())

    def eligible(self):
        allowed={"voice":("4","null"),"menu":("1","null")}
        return (self.device.trial_device() and self.bound and not self.shown and self.menu
                and self.choice.power in allowed.get(self.policy,())
                and self.shortcut in ("absent","n/a"))

    def advice(self):
        if not self.device.trial_device():
            return "这台手机只支持检查。请在系统设置里调整电源键。"
        if not self.bound:
            return "请在系统设置里选好数字助理，再运行 check。"
        if self.device.family=="OPPO":
            if self.can_relay():
                return "这台手机可以用本地辅助程序转接长按。手机重启后需要重新启动。"
            if self.shortcut=="xiaobu":
                return "长按可能直接打开小布。先在设置里查看「长按电源键」和「小布唤醒」。"
            if self.shortcut=="xiaobu-off":
                return "小布的按键唤醒已关。请在解锁后长按电源键，确认实际打开的应用。"
            if self.shortcut=="unknown":
                return "未能确认小布的按键设置。请在手机里查看「长按电源键」。"
        if self.shortcut not in ("absent","n/a"):
            return "请先到「快捷手势」查看长按电源键有没有单独指定应用。"
        if self.configured():
            return "按键已设为默认助理。长按电源键试一下，或运行 observe 查看两次长按结果。"
        if self.eligible():
            return "可以试用。请先确认有其他方式打开关机菜单，并阅读 docs/Brands.md。"
        if self.shown:
            return "请收起助理窗口，再运行 check。"
        return "暂时无法安全调整长按设置。请在手机的电源键菜单里查看可用选项。"

    def summary(self):
        # Only fixed categories, no arbitrary device strings, app names or identifiers.
        return {"family":self.device.family, "api":self.device.sdk if re.fullmatch(r"\d{2}",self.device.sdk) else "?",
                "service_verified":bool(self.choice.target), "binding_matches":self.bound,
                "policy":self.policy, "alternate_menu":self.menu, "shortcut":self.shortcut,
                "power_setting":self.choice.power if self.choice.power in ("1","4","5","null") else "other",
                "trial_eligible":self.eligible(), "physical_result":"unverified"}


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
        if props[1].upper()!="HONOR" or props[2]!="BKQ-AN10" or props[4]!="0":
            return Device(*props[1:],False,"?")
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

    def choice(self,device=None):
        device=device or self.device()
        if device.user!="0" or not (device.hardware() or device.family):
            raise Stop("当前厂商或用户不在支持范围内。")
        # Empty and multiple holders are deliberately distinct from the last valid choice.
        try:
            role=self.shell("cmd role get-role-holders --user 0 "+ROLE)
        except Stop:
            if not device.family:
                raise
            role=dump_holder(self.shell("dumpsys role"))
        raw=self.shell("settings --user 0 get secure assistant")
        selected=normalize(raw)
        target=""
        if (PACKAGE.fullmatch(role) and role!=YO and selected.startswith(role+"/")
                and selected in self.services(role)):
            target=selected
        read_key="settings --user 0 get secure "+KEY if device.hardware() else "echo skipped"
        vals=self.shell("settings --user 0 get secure "+VOICE+"; "+read_key+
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

    def session(self,target):
        out=self.shell("dumpsys voiceinteraction | grep -E 'mComponent=|mBound=|mShown='; echo END")
        # A visible VoiceInteractionSessionConnection also prints its own mBound
        # after mShown. Only the preceding service block identifies the provider.
        service=out.partition("mShown=")[0]
        bound=bool(target and normalize(field(out,"mComponent"))==target and field(service,"mBound")=="true")
        shown=field(out,"mShown")
        if "mShown=" in out and shown not in ("true","false"):
            return False,False
        return bound,shown=="true"

    def probe(self,d=None):
        d=d or self.device()
        if not d.family or d.user!="0":
            raise Stop("此命令仅适用于小米、OPPO、vivo 系列主用户。")
        c=self.choice(d)
        bound,shown=self.session(c.target)
        out=self.shell("dumpsys window policy | grep -E 'm(LongPressOnPowerBehavior|VeryLongPressOnPowerBehavior|PowerVolUpBehavior)='; echo END")
        policy={"LONG_PRESS_POWER_ASSISTANT":"assistant","LONG_PRESS_POWER_GO_TO_VOICE_ASSIST":"voice",
                "LONG_PRESS_POWER_GLOBAL_ACTIONS":"menu"}.get(field(out,"mLongPressOnPowerBehavior"),"unknown")
        menu=(field(out,"mVeryLongPressOnPowerBehavior")=="VERY_LONG_PRESS_POWER_GLOBAL_ACTIONS"
              or field(out,"mPowerVolUpBehavior")=="POWER_VOLUME_UP_BEHAVIOR_GLOBAL_ACTIONS")
        shortcut="n/a"
        if d.family=="Xiaomi":
            try:
                value=self.shell("settings --user 0 get system long_press_power_key")
                shortcut={"null":"absent","launch_voice_assistant":"vendor-assistant",
                          "launch_google_search":"google-search"}.get(value,"other")
            except Stop:
                shortcut="unknown"
        elif d.family=="OPPO":
            # The OPPO key dispatcher can handle a press even when Android reports
            # LONG_PRESS_POWER_ASSISTANT. Never replace a ColorOS action with a
            # speculative global setting.
            try:
                value=self.shell("settings --user 0 get secure "+OPPO_WAKE)
                shortcut={"1":"xiaobu","0":"xiaobu-off","null":"absent"}.get(value,"unknown")
                if d.model.upper()=="PMX110" and shortcut=="absent":
                    shortcut="unknown"
            except Stop:
                shortcut="unknown"
        return Probe(d,c,bound and c.target==c.voice,policy,menu,shortcut,shown)

    def observe(self,start=None):
        p=start or self.probe()
        if not p.bound or p.shown:
            raise Stop("请先确认已绑定所选服务并收起所有助理窗口。")
        def wait_for(shown):
            deadline=time.monotonic()+45
            while time.monotonic()<deadline:
                bound,visible=self.session(p.choice.target)
                if not bound:
                    raise Stop("绑定丢失或已变化，无法确认。")
                if visible==shown:
                    return
                time.sleep(0.45)
            raise Stop("没有在时限内观察到预期会话变化，结果未确认。")
        for i in (1,2):
            print(f"第 {i} 轮 · 请解锁后长按实体电源键一次，保持浮层，等待提示。",flush=True)
            wait_for(True)
            print("检测到会话。请收起浮层。",flush=True)
            wait_for(False)
            if i==1:
                print("请息屏再解锁，等下一轮提示。",flush=True)
                time.sleep(15)
            if self.probe()!=p:
                raise Stop("复查时绑定、选择、设备或按键策略已变化。")
        print("已观察到两轮所选服务会话。请本人核对触发方式和浮层内容。")

    def verify_switch(self):
        first=self.probe()
        print("只读验证。请自行切换和切回系统默认助理，工具不会替你修改或恢复选择。")
        self.observe(first)
        for returning in (False,True):
            input(("请自行选回最初的助理" if returning else "请自行选择另一个兼容助理")+"，待系统稳定后回车 > ")
            current=self.probe()
            same=current.choice.target==first.choice.target
            if current.device!=first.device or not current.bound or same!=returning:
                raise Stop("选择、设备或实际绑定不符合本轮预期。请自行核对系统选择。")
            self.observe(current)
        print("原助理、另一助理和切回后均观察到会话。请核对六次实际长按结果。")

    def token(self,d):
        build=self.shell("getprop ro.build.fingerprint")
        if not build or build=="unknown":
            raise Stop("无法核对系统构建版本。")
        return hashlib.sha256(json.dumps([self.identity,d.brand,d.model,d.sdk,d.user,build]).encode()).hexdigest()

    def restore(self,path):
        with open(path,encoding="utf8") as f:
            try:
                record=json.loads(f.read(1024))
            except ValueError:
                raise Stop("备份无效。")
        d=self.device()
        if (not d.trial_device() or not isinstance(record,dict) or record.get("device")!=self.token(d)
                or record.get("before") not in ("1","4","null") or record.get("format")!="assistkeep-power-1"):
            raise Stop("备份与设备、主用户或版本不匹配。")
        before=record["before"]
        get="settings get global "+POWER
        current=self.shell(get)
        if current==before:
            print("原值已保留。")
            return
        if current!="5" or self.device()!=d or self.shell(get)!="5":
            raise Stop("长按设置或设备已变化，未覆盖新值。")
        self.shell("settings delete global "+POWER if before=="null" else "settings put global "+POWER+" "+before)
        if self.device()!=d or self.shell(get)!=before:
            raise Stop("无法确认还原，请在系统菜单复核。")
        print("已复查全局长按设置原值。")

    def trial(self,path):
        p=self.probe()
        if not p.eligible():
            raise Stop(p.advice())
        print("即将临时改变全机长按行为。请先实测其他方式能打开关机菜单，退出菜单后继续。")
        if input("已确认并同意试用请输入 MENU，其他输入取消 > ").strip()!="MENU":
            raise Stop("取消试用。")
        record={"format":"assistkeep-power-1","device":self.token(p.device),"before":p.choice.power}
        with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:
            json.dump(record,f)
            f.flush()
            os.fsync(f.fileno())
        if self.probe()!=p or self.device()!=p.device or self.token(p.device)!=record["device"]:
            raise Stop("设备、选择或策略发生变化，未试写。")
        print("已保存原值。若连接中断，请重连并用 restore-power --apply --backup 指定同一文件。",flush=True)
        keep=False
        try:
            self.shell("settings put global "+POWER+" 5")
            time.sleep(1)
            wanted=dataclasses.replace(p,policy="assistant",choice=dataclasses.replace(p.choice,power="5"))
            if self.probe()!=wanted:
                raise Stop("实际策略、绑定或备用关机入口未通过复查。")
            self.observe(wanted)
            if input("两次均为所选助理且关机入口正常，输入 KEEP 保留。回车还原 > ").strip()=="KEEP":
                if self.probe()!=wanted:
                    raise Stop("设置已变化，取消保留。")
                keep=True
                print("已保留长按设置，请妥善保管本地备份。")
        finally:
            if not keep:
                try:
                    self.restore(path)
                except (OSError,Stop,subprocess.TimeoutExpired,KeyboardInterrupt) as e:
                    raise Stop("尚未确认还原。重连原设备，用 restore-power --apply --backup 指定原文件。") from e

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
        if d.family and d.user=="0":
            probe=self.probe(d)
            print(GUIDES[d.family])
            print("当前选择　"+(probe.choice.target or "未选兼容服务或无法核对角色"))
            print("实际服务与选择一致　"+("是" if probe.bound else "未确认"))
            policy={"assistant":"默认助理","voice":"语音入口","menu":"电源菜单"}.get(probe.policy,"未确认")
            print("系统长按策略　"+policy)
            if d.family=="Xiaomi":
                label={"vendor-assistant":"厂商助理","google-search":"Google 搜索","absent":"未设置",
                       "other":"其他动作"}.get(probe.shortcut,"读取失败")
                print("厂商快捷动作　"+label)
            elif d.family=="OPPO":
                label={"xiaobu":"已开启","xiaobu-off":"已关闭","absent":"没有此项"}.get(probe.shortcut,"未确认")
                print("小布电源键唤醒　"+label)
                if d.color_key():
                    relay=ColorOS(self)
                    state=relay.status()
                    print("本地辅助程序　"+{"stopped":"未运行","running":"运行中"}.get(state,"请检查"))
                    if state=="running":
                        if probe.can_relay() and probe.shortcut=="xiaobu-off":
                            print("解锁后长按试一下。需要暂停时，可在手机面板关闭响应。")
                        elif probe.shown:
                            print("请先收起助理浮层，再运行 check。")
                        elif not probe.bound:
                            print("请重新选择兼容的默认数字助理。")
                        else:
                            print("按键设置已变化，暂不转接。")
                        print("停止并恢复原按键时，将 check 换成 oppo-stop --apply。")
                        return probe.can_relay() and probe.shortcut=="xiaobu-off"
                    if state=="stopped" and probe.can_relay() and relay.profile(d):
                        print(probe.advice())
                        print("安装本版 APK 后，可将 check 换成 oppo-start --apply。详见 docs/OPPO.md。")
                        return False
                    if not probe.bound:
                        print("请在系统设置里选择兼容的默认数字助理。")
                    elif probe.shown:
                        print("请先收起助理浮层，再运行 check。")
                    else:
                        print("当前条件不适合启动转接。请查看 docs/OPPO.md。")
                    return False
            print(probe.advice())
            if probe.eligible():
                print("试用会影响所有用户。需要试用时，将 check 换成以下参数。")
                print("try-power --apply --backup ../assistkeep-power.json")
            return probe.configured()
        if d.brand.upper()!="HONOR" or d.model!="BKQ-AN10" or d.user!="0":
            print("暂不支持此厂商、型号或用户。未执行修复。")
            return False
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
        if ok:
            print("配置与系统绑定一致。请息屏解锁后再试一次长按。")
        else:
            if d.sdk!="37":
                print("Android 主版本已变化，暂停修复按键。")
            elif not c.target:
                print("请先在系统设置中选择支持语音交互的数字助理。")
            elif not c.known_keys():
                print("未识别的按键设置，请保留原值。")
            elif d.enabled=="3" and c.voice==c.target and c.power=="5" and c.key=="none":
                print("设置已保存，系统还没切换。请在手机上重新选择数字助理，再运行 check。")
            else:
                print("如需修复，先记下这一行，以便恢复。")
                print(f"原值　YOYO={d.enabled}　专用入口={c.key}　长按={c.power}")
                print("修复会停用 YOYO，可能影响语音、AI 键和部分翻译功能。")
                print("确认要修复时，将 check 换成 repair --apply。详见 docs/Start.md。")
        return bool(ok)


class ColorOS:
    """One opt-in, reversible key relay. Never writes the assistant role or voice service."""
    source = Path(__file__).resolve().with_name("coloros.sh")
    remote = HELPER+"/relay.sh"
    key = "settings --user 0 get secure "+OPPO_WAKE
    private = ('[ ! -L '+HELPER+' ] && [ "$(stat -c %u:%a '+HELPER+')" = 2000:700 ]')
    # Reading status never creates a directory, starts a process or writes a setting.
    check = ('if [ ! -e '+HELPER+' ]; then echo stopped; elif ! ( '+private+' ); then echo unknown; '
             'else cd '+HELPER+' || exit 1; if [ -e mobile ] || [ -L mobile ] || [ -L lock ]; then echo unknown; '
             'elif [ ! -e lock ] || flock -n -s 0 <lock; then echo stopped; '
             'elif [ -f ready ] && [ ! -f stop ]; then echo running; else echo changing; fi; fi')

    def __init__(self,bridge):
        self.b=bridge

    def profile(self,d):
        return (d.color_key() and self.b.shell("getprop ro.build.version.oplusrom")=="V17.0.0"
                and "package:"+OPPO_APP in self.b.shell("pm list packages -s --user 0 "+OPPO_APP).splitlines())

    def status(self):
        state=self.b.shell(self.check)
        return state if state in ("stopped","running","changing") else "unknown"

    def apk(self):
        name=PRESS.split("/")[0]
        if "package:"+name+" versionCode:10310" not in self.b.shell(
                "pm list packages --show-versioncode --user 0 "+name).splitlines():
            raise Stop("请先在手机安装配套的 AssistKeep 1.3.1 APK。")
        if PRESS not in self.b.shell("cmd package resolve-activity --brief --user 0 -n "+PRESS).splitlines():
            raise Stop("未找到本版长按入口，检查手机应用是否启用。")
        path=self.b.shell("pm path --user 0 "+name)
        if not re.fullmatch(r"package:/data/app/[a-zA-Z0-9_+=./~-]+/base\.apk",path) or ".." in path:
            raise Stop("无法核对手机面板安装路径。")
        value=self.b.shell("sha256sum "+shlex.quote(path[8:])).split()
        if not value or not re.fullmatch("[0-9a-f]{64}",value[0]):
            raise Stop("无法确认已安装的 APK。")
        return value[0]

    def stage(self):
        digest=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.b.shell("umask 077; if [ ! -e "+HELPER+" ]; then mkdir -m 700 "+HELPER+" || exit 1; fi; "
                     +self.private+' && [ ! -L '+self.remote+' ] && [ ! -L '+HELPER+'/lock ] || exit 1')
        if self.status()!="stopped":
            raise Stop("辅助程序状态已变化，请重新检查。")
        existing=self.b.shell('if [ -e '+self.remote+' ]; then sha256sum '+self.remote+'; else echo new; fi')
        if existing=="new":
            self.b.adb("push",str(self.source),self.remote)
        elif not existing.startswith(digest+" "):
            raise Stop("手机上有其他版本的辅助脚本，请先用对应版本停止并清理。")
        if not self.b.shell("sha256sum "+self.remote).startswith(digest+" "):
            raise Stop("上传的辅助脚本与电脑端不一致。")

    def control(self,action,apk=None):
        if action=="start" and apk and re.fullmatch("[0-9a-f]{64}",apk):
            args="start "+apk
        elif action=="stop" and apk is None:
            args="stop"
        else:
            raise Stop("无效的辅助命令。")
        digest=hashlib.sha256(self.source.read_bytes()).hexdigest()
        cmd=(self.private+' && [ ! -L '+self.remote+' ] && '
             '[ "$(sha256sum '+self.remote+' | cut -c1-64)" = '+digest+' ] || exit 1; '
             '/system/bin/sh '+self.remote+" "+args)
        return self.b.shell(cmd)

    def save(self,path,d,before):
        record={"format":"assistkeep-oppo-1","device":self.b.token(d),"before":before}
        if Path(path).exists():
            old=self.load(path,d)
            if before!=old["before"] and before!="0":
                raise Stop("旧备份与目前的小布设置不一致，请用 --backup 指定一个新文件。")
            return old
        with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w") as f:
            json.dump(record,f)
            f.flush()
            os.fsync(f.fileno())
        return record

    def load(self,path,d):
        try:
            with open(path,encoding="utf8") as f:
                record=json.loads(f.read(2048))
        except (ValueError,FileNotFoundError):
            raise Stop("未找到有效的 OPPO 备份。请使用启动时的备份文件或在手机上恢复按键。")
        if (not isinstance(record,dict) or record.get("format")!="assistkeep-oppo-1"
                or record.get("before") not in ("0","1") or record.get("device")!=self.b.token(d)):
            raise Stop("OPPO 备份不属于这台手机或本次固件。请在系统设置里核对按键。")
        return record

    def restore(self,record,d):
        if not self.profile(d) or self.b.device()!=d or self.b.token(d)!=record["device"]:
            raise Stop("设备或系统版本已变，未改动按键。")
        current=self.b.shell(self.key)
        if current==record["before"]:
            return
        if (record["before"]!="1" or current!="0" or self.status()!="stopped"
                or self.b.device()!=d or self.b.shell(self.key)!="0"):
            raise Stop("按键或辅助程序状态有变化，未覆盖。")
        self.b.shell("settings --user 0 put secure "+OPPO_WAKE+" 1")
        if self.b.shell(self.key)!="1":
            raise Stop("未确认小布按键已恢复，请在设置里核对。")

    def halt(self,d):
        if self.b.device()!=d:
            raise Stop("手机或用户已变化，停止操作。")
        state=self.status()
        if state in ("changing","running") and self.control("stop")!="stopped":
            raise Stop("尚未确认辅助程序已退出，请重新检查。")
        if self.status()!="stopped":
            raise Stop("无法确认辅助程序状态。")
        # Remove only this version's script and its private runtime markers.
        digest=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.b.shell('if [ -d '+HELPER+' ]; then '+self.private+' || exit 1; cd '+HELPER+' || exit 1; '
                     '[ -f relay.sh ] || exit 0; [ ! -L relay.sh ] && [ ! -L lock ] || exit 1; '
                     '[ "$(sha256sum relay.sh | cut -c1-64)" = '+digest+' ] || exit 1; '
                     'exec 9>>lock; flock -n 0 <&9 || exit 1; '
                     'for f in ready stop relay.sh lock; do [ ! -f "$f" ] || unlink "$f" || exit 1; done; '
                     'cd /; rmdir '+HELPER+' || exit 1; fi')

    def start(self,path):
        p=self.b.probe()
        d=p.device
        if not self.profile(d) or not p.can_relay():
            raise Stop("请核对机型、系统版本、默认助理和小布开关，收起浮层再试。")
        state=self.status()
        if state=="running":
            self.load(path,d)
            if p.shortcut!="xiaobu-off":
                raise Stop("小布已重新接管按键。请先停止辅助程序。")
            print("辅助程序已在运行，无需重复启动。")
            return
        if state!="stopped":
            raise Stop("辅助程序状态不明，请先检查。")
        apk=self.apk()
        before="1" if p.shortcut=="xiaobu" else "0"
        record=self.save(path,d,before)
        self.stage()
        if (self.b.probe()!=p or self.b.token(d)!=record["device"] or self.apk()!=apk
                or self.status()!="stopped" or self.b.shell(self.key)!=before):
            raise Stop("设备、按键或助理已变化，未改动设置。")
        print("已保存按键原值。断线时请用同一份备份运行 oppo-stop --apply。",flush=True)
        try:
            if before=="1":
                self.b.shell("settings --user 0 put secure "+OPPO_WAKE+" 0")
            wanted=dataclasses.replace(p,shortcut="xiaobu-off")
            if self.b.probe()!=wanted or self.control("start",apk)!="running":
                raise Stop("ColorOS 未接受按键设置或辅助程序未启动。")
            time.sleep(0.45)
            if self.b.probe()!=wanted or self.status()!="running":
                raise Stop("复查时助理、按键或运行状态已发生变化。")
        except (Stop,OSError,subprocess.TimeoutExpired,KeyboardInterrupt) as error:
            try:
                self.halt(d)
                self.restore(record,d)
            except (Stop,OSError,subprocess.TimeoutExpired,KeyboardInterrupt) as failure:
                raise Stop("尚未确认还原。请重新连接，用原备份运行 oppo-stop --apply。") from failure
            raise Stop("启动中断，已停止并复查原按键。") from error
        print("转接已启动。解锁后长按一次，息屏再解锁试第二次。手机重启后需重新启动。")

    def stop(self,path):
        d=self.b.device()
        if d.brand!="OPPO" or d.model!="PMX110" or d.user!="0":
            raise Stop("只允许在原 OPPO 主用户停止。")
        self.halt(d)
        print("已确认辅助程序停止。")
        self.restore(self.load(path,d),d)
        print("已复查小布按键原值，默认数字助理保留当前选择。")


def main():
    p=argparse.ArgumentParser(description="AssistKeep · 查看长按电源键会唤起哪个助理",
        formatter_class=argparse.RawDescriptionHelpFormatter,epilog="""首次连接
  check           检查设置与实际绑定（默认，只读）
  list            列出手机上注册的兼容语音服务
  panel           打开已安装的手机检查面板

原厂助手设置（适用设备）
  repair          停用 YOYO 并修复按键，需 --apply
  disable-yoyo    只停用 YOYO，需 --apply

观察和试用（适用设备）
  report          生成可供反馈的分类报告
  observe         观察两轮长按，需本人按键
  verify-switch   跟随本人切换助理并切回，全程只读
  try-power       试改全局长按，先读 docs/Brands.md
  restore-power   用原备份恢复全局长按
  试改和恢复均需 --apply --backup 文件路径

ColorOS 本地转接（需配套 APK）
  oppo-start      暂停小布电源键唤醒并启动本机辅助程序，需 --apply
  oppo-stop       退出辅助程序并恢复小布按键，需 --apply
  默认备份在 ../assistkeep-oppo.json。详情见 docs/OPPO.md""")
    p.add_argument("-s","--serial",help="设备标识，多个连接时必填")
    p.add_argument("--adb",default=os.environ.get("ADB","adb"))
    p.add_argument("--port",type=int,help="本机 ADB 服务端口")
    p.add_argument("action",metavar="命令",nargs="?",default="check",choices=("check","list","disable-yoyo","repair","panel",
                   "report","observe","verify-switch","try-power","restore-power","oppo-start","oppo-stop"))
    p.add_argument("--apply",action="store_true",help="明确允许写入。repair 与 disable-yoyo 仅适用于受支持的荣耀机型")
    p.add_argument("--backup",help="试用时新建的本地备份文件，恢复时使用同一文件")
    args=p.parse_args()
    if args.action in ("disable-yoyo","repair") and not args.apply:
        p.error("写入需 --apply。YOYO 相关语音、AI 键和翻译功能可能不可用。")
    if args.action in ("try-power","restore-power") and not (args.apply and args.backup):
        p.error("试用或还原全局长按设置需要 --apply 和 --backup 文件路径。")
    if args.action in ("oppo-start","oppo-stop") and not args.apply:
        p.error("ColorOS 本地转接会影响小布按键，请阅读 docs/OPPO.md 后加 --apply。")
    b=Bridge(args.adb,args.serial,args.port)
    if args.action=="list":
        if b.device().user!="0":
            raise Stop("请切回主用户。")
        print("\n".join(sorted(b.services())) or "没有可确认的服务。")
    elif args.action=="report":
        print(json.dumps(b.probe().summary(),ensure_ascii=False,indent=2))
    elif args.action=="observe":
        b.observe()
    elif args.action=="verify-switch":
        b.verify_switch()
    elif args.action=="try-power":
        b.trial(args.backup)
    elif args.action=="restore-power":
        b.restore(args.backup)
    elif args.action=="oppo-start":
        ColorOS(b).start(args.backup or OPPO_BACKUP)
    elif args.action=="oppo-stop":
        ColorOS(b).stop(args.backup or OPPO_BACKUP)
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
    except FileExistsError:
        sys.exit("备份路径已存在，请使用新文件名。")
    except FileNotFoundError as e:
        if e.filename and os.path.basename(e.filename).lower() in ("adb","adb.exe"):
            sys.exit("找不到 adb。请按 docs/Start.md 设置 Android 平台工具，再重试。")
        sys.exit("找不到文件，请核对 ADB 和备份路径。")
    except (KeyboardInterrupt,EOFError):
        sys.exit("交互已中止，请核对手机当前设置。")
    except (Stop,OSError,subprocess.TimeoutExpired) as e:
        print("已中止。",str(e) if isinstance(e,Stop) else "请检查 ADB 路径和设备连接。",file=sys.stderr)
        sys.exit(1)
