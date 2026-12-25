"""Offline ColorOS profiles. No ADB executable, applications or identifiers are used."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from assistkeep import ColorOS, OPPO_APP, OPPO_WAKE, POWER, PRESS, VOICE, Stop
from test_brands import Android
from test_bridge import ONE, TWO, A, B


class ColorPhone(Android):
    def __init__(self,wake="1"):
        super().__init__("OPPO","null")
        self.info=replace(self.info,model="PMX110",sdk="37")
        self.policy="ASSISTANT"
        self.vals[OPPO_WAKE]=wake
        self.menu=False
        self.version="V17.0.0"
        self.app=True
        self.speech=True
        self.running=False
        self.remote=None
        self.interrupt=False
        self.started=0
        self.removed=0

    def adb(self,action,path,remote):
        assert action=="push" and remote==ColorOS.remote and Path(path)==ColorOS.source
        self.remote=hashlib.sha256(Path(path).read_bytes()).hexdigest()

    def shell(self,cmd):
        if cmd=="getprop ro.build.version.oplusrom":
            return self.version
        if cmd=="pm list packages -s --user 0 "+OPPO_APP:
            return "package:"+OPPO_APP if self.speech else ""
        if cmd.startswith("pm list packages --show-versioncode"):
            return "package:dev.assistkeep.guard versionCode:10302" if self.app else ""
        if cmd.startswith("cmd package resolve-activity"):
            return PRESS
        if cmd.startswith("pm path --user 0"):
            return "package:/data/app/~~test/guard/base.apk"
        if cmd=="sha256sum '/data/app/~~test/guard/base.apk'":
            return "a"*64+"  /data/app/~~test/guard/base.apk"
        if cmd==ColorOS.check:
            return "running" if self.running else "stopped"
        if cmd.startswith("umask 077;"):
            return ""
        if cmd.startswith("if [ -e "+ColorOS.remote) or cmd=="sha256sum "+ColorOS.remote:
            return self.remote+"  "+ColorOS.remote if self.remote else "new"
        if cmd.startswith(ColorOS.private):
            assert self.remote and self.remote in cmd
            if cmd.endswith("start "+"a"*64):
                self.started+=1
                self.running=True
                if self.interrupt:
                    raise Stop("lost response")
                return "running"
            if cmd.endswith(" stop"):
                self.running=False
                return "stopped"
        if cmd.startswith("if [ -d ") and "unlink" in cmd:
            assert not self.running
            self.remote=None
            self.removed+=1
            return ""
        return super().shell(cmd)


class ColorOSTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"oppo.json"
        for mock in (patch("builtins.print"),patch("assistkeep.time.sleep")):
            mock.start()
            self.addCleanup(mock.stop)

    def test_active_android_policy_is_not_proof_of_physical_key(self):
        for value,expected in (("1","xiaobu"),("0","xiaobu-off"),("null","unknown"),("2","unknown")):
            p=ColorPhone(value)
            self.assertEqual(p.probe().shortcut,expected)
            self.assertFalse(p.probe().configured())
            self.assertFalse(p.report())
            with self.assertRaises(Stop): p.trial(self.path)
            self.assertFalse(p.writes)
            self.assertFalse(p.running)
            self.assertFalse(self.path.exists())

    def test_start_repeat_switch_and_stop(self):
        p=ColorPhone()
        helper=ColorOS(p)
        helper.start(self.path)
        helper.start(self.path)
        self.assertTrue(p.report())
        self.assertEqual(1,p.started)
        self.assertEqual(["settings --user 0 put secure "+OPPO_WAKE+" 0"],p.writes)
        self.assertEqual("null",p.vals[POWER])
        for name,component,ready in ((TWO,B,True),("","",False),(ONE,A,True),(TWO,B,True)):
            p.role,p.selected,p.vals[VOICE]=name,component,component
            self.assertEqual(p.report(),ready)
        helper.stop(self.path)
        helper.stop(self.path)
        self.assertEqual(p.writes[-1],"settings --user 0 put secure "+OPPO_WAKE+" 1")
        self.assertFalse(p.running)
        self.assertIsNone(p.remote)
        self.assertEqual((TWO,B,B),(p.role,p.selected,p.vals[VOICE]))
        self.assertEqual(2,len(p.writes))
        self.assertEqual(set(json.loads(self.path.read_text())),{"format","device","before"})

    def test_previously_disabled_and_reboot(self):
        for original in ("0","1"):
            p=ColorPhone(original)
            path=self.path.with_name(original)
            helper=ColorOS(p)
            helper.start(path)
            p.running=False
            helper.start(path)
            helper.stop(path)
            self.assertEqual(original,p.vals[OPPO_WAKE])
            self.assertEqual(2 if original=="1" else 0,len(p.writes))

    def test_guardrails(self):
        for reason in ("different-model","other-user","other-api","other-rom","absent","unbound",
                       "active","not-system","setting","unselected","conflict","apk","other-script"):
            p=ColorPhone()
            if reason=="different-model": p.info=replace(p.info,model="PJZ110")
            if reason=="other-user": p.info=replace(p.info,user="10")
            if reason=="other-api": p.info=replace(p.info,sdk="38")
            if reason=="other-rom": p.version="V18"
            if reason=="absent": p.vals[OPPO_WAKE]="null"
            if reason=="unbound": p.bound=False
            if reason=="active": p.visible=[True]
            if reason=="not-system": p.speech=False
            if reason=="setting": p.vals[POWER]="1"
            if reason=="unselected": p.selected=""
            if reason=="conflict": p.role=TWO
            if reason=="apk": p.app=False
            if reason=="other-script": p.remote="0"*64
            with self.subTest(reason=reason), self.assertRaises(Stop):
                ColorOS(p).start(self.path.with_name(reason))
            self.assertFalse(p.running)
            self.assertFalse(p.writes)

    def test_disconnect_after_launch_rolls_back(self):
        p=ColorPhone()
        p.interrupt=True
        with self.assertRaisesRegex(Stop,"已停止"):
            ColorOS(p).start(self.path)
        self.assertFalse(p.running)
        self.assertEqual("1",p.vals[OPPO_WAKE])
        self.assertEqual(2,len(p.writes))

    def test_stop_even_if_backup_missing_or_stale(self):
        for reason in ("removed","new-rom","invalid"):
            p=ColorPhone()
            path=self.path.with_name(reason)
            h=ColorOS(p)
            h.start(path)
            if reason=="removed": path.unlink()
            if reason=="new-rom": p.boot="other build"
            if reason=="invalid": path.write_text("{}")
            with self.assertRaises(Stop): h.stop(path)
            self.assertFalse(p.running)
            self.assertEqual(1,len(p.writes))
            self.assertEqual("0",p.vals[OPPO_WAKE])

    def test_no_overwrite_after_change_or_race(self):
        p=ColorPhone()
        h=ColorOS(p)
        real_stage=h.stage
        def switched():
            real_stage()
            p.role,p.selected,p.vals[VOICE]=TWO,B,B
        with patch.object(h,"stage",side_effect=switched), self.assertRaises(Stop):
            h.start(self.path)
        self.assertFalse(p.writes)
        h.start(self.path)
        p.vals[OPPO_WAKE]="custom"
        with self.assertRaises(Stop):
            h.stop(self.path)
        self.assertFalse(p.running)
        self.assertEqual("custom",p.vals[OPPO_WAKE])
        self.assertEqual((TWO,B),(p.role,p.selected))
