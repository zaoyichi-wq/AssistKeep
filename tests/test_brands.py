"""Offline transport transcripts for the experimental Android power policy."""
import json
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from test_bridge import A, B, ONE, TWO, MockPhone
from assistkeep import Device, KEY, POWER, VOICE, YO, OPPO_WAKE, Stop, dump_holder, field


class Android(MockPhone):
    def __init__(self,brand="Xiaomi",power="4"):
        super().__init__()
        self.info=Device(brand,"example_model","36","0",False,"?")
        self.vals[POWER]=power
        self.shortcut="null"
        self.menu=True
        self.boot="test build"
        self.visible=[]
        self.policy=None
        self.bound=True
        self.commands=[]

    def shell(self,cmd):
        self.commands.append(cmd)
        if YO in cmd or KEY in cmd or "disable-user" in cmd:
            raise AssertionError("Unexpected HONOR command: "+cmd)
        if cmd=="getprop ro.build.fingerprint":
            return self.boot
        if cmd.startswith("settings --user 0 get secure "+VOICE):
            return "\n".join([self.vals[VOICE],"skipped",self.vals[POWER],"END"])
        if cmd=="settings --user 0 get system long_press_power_key":
            return self.shortcut
        if cmd=="settings --user 0 get secure "+OPPO_WAKE:
            return self.vals.get(OPPO_WAKE,"null")
        if cmd=="settings get global "+POWER:
            return self.vals[POWER]
        if cmd.startswith("dumpsys voiceinteraction"):
            visible=self.visible.pop(0) if self.visible else False
            return ("mComponent="+self.vals[VOICE]+"\nmBound="+str(self.bound).lower()
                    +("\n    mShown=true\n    mBound=true" if visible else ""))
        if cmd.startswith("dumpsys window policy"):
            policy=self.policy or {"4":"GO_TO_VOICE_ASSIST","5":"ASSISTANT","1":"GLOBAL_ACTIONS",
                                   "null":"GO_TO_VOICE_ASSIST"}.get(self.vals[POWER],"OTHER")
            return ("mLongPressOnPowerBehavior=LONG_PRESS_POWER_"+policy+
                    ("\nmVeryLongPressOnPowerBehavior=VERY_LONG_PRESS_POWER_GLOBAL_ACTIONS" if self.menu else ""))
        if cmd in ["settings put global "+POWER+" "+v for v in ("1","4","5")] + ["settings delete global "+POWER]:
            self.writes.append(cmd)
            self.vals[POWER]="null" if "delete" in cmd else cmd.split()[-1]
            return ""
        return super().shell(cmd)

    def two_rounds(self):
        # baseline, pre-write, post-write, shown, hidden, review, shown, hidden, review, keep
        self.visible=[False,False,False,True,False,False,True,False,False,False]


class BrandTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.path=Path(temp.name)/"assistkeep-power.json"
        self.addCleanup(temp.cleanup)
        for mock in (patch("builtins.print"),patch("assistkeep.time.sleep")):
            mock.start()
            self.addCleanup(mock.stop)

    def test_isolation_and_read_only(self):
        for brand in ("Xiaomi","Redmi","poco","oppo","VIVO","iQOO"):
            p=Android(brand,"5")
            self.assertTrue(p.report())
            self.assertTrue(p.probe().configured())
            with self.assertRaises(Stop): p.stop_yoyo()
            with self.assertRaises(Stop): p.repair()
            self.assertEqual(p.writes,[])
            self.assertEqual(any("long_press_power_key" in c for c in p.commands),p.info.family=="Xiaomi")

    def test_outside_profile(self):
        for brand,user in (("realme","0"),("Huawei","0"),("OnePlus","0"),("OPLUS","0"),("vivo","10")):
            p=Android(brand)
            p.info=replace(p.info,user=user)
            with self.assertRaises(Stop): p.trial(self.path)
            self.assertFalse(p.report())
            self.assertFalse(p.writes)
            self.assertFalse(any("settings" in cmd for cmd in p.commands))

    def test_private_shortcuts_and_unknown(self):
        for value in ("launch_voice_assistant","launch_google_search","none","","custom-action"):
            p=Android()
            p.shortcut=value
            with self.assertRaises(Stop): p.trial(self.path)
            self.assertFalse(p.writes)
        p=Android("OPPO")
        p.info=replace(p.info,model="PJZ110")
        with self.assertRaises(Stop): p.trial(self.path)

    def test_plain_language_check_keeps_machine_report_stable(self):
        p=Android("Xiaomi","4")
        p.shortcut="launch_google_search"
        with patch("builtins.print") as output:
            self.assertFalse(p.report())
            output.assert_any_call("系统长按策略　语音入口")
            output.assert_any_call("厂商快捷动作　Google 搜索")
            self.assertNotIn("--apply",str(output.call_args_list))
        self.assertEqual(p.probe().summary()["shortcut"],"google-search")
        self.assertEqual(p.writes,[])

    def test_trial_suggestion_only_on_eligible_devices(self):
        for maker in ("Xiaomi","OPPO","vivo"):
            p=Android(maker,"4")
            for menu in (True,False):
                p.menu=menu
                with patch("builtins.print") as output:
                    self.assertFalse(p.report())
                    self.assertEqual("try-power --apply --backup" in str(output.call_args_list),menu)
                    self.assertNotIn("repair --apply",str(output.call_args_list))
            self.assertFalse(p.writes)

    def test_service_changes_and_missing_choice(self):
        p=Android("vivo")
        for role,selected,voice,ok in ((TWO,B,A,False),(TWO,B,B,True),("", "",B,False),
                                       (ONE,ONE+"/.Activity",A,False),(ONE,A,A,True)):
            p.role,p.selected,p.vals[VOICE]=role,selected,voice
            self.assertEqual(p.probe().eligible(),ok)
        self.assertFalse(p.writes)

    def test_fail_closed(self):
        for change in ("new-api","old-api","menu","policy","unknown","mismatch","unbound","shown","configured"):
            p=Android()
            if change=="new-api": p.info=replace(p.info,sdk="38")
            if change=="old-api": p.info=replace(p.info,sdk="32")
            if change=="menu": p.menu=False
            if change=="policy": p.policy="UNRECOGNIZED"
            if change=="unknown": p.vals[POWER]="3"
            if change=="mismatch": p.policy="GLOBAL_ACTIONS"
            if change=="unbound": p.bound=False
            if change=="shown": p.visible=[True]
            if change=="configured": p.vals[POWER]="5"
            with self.assertRaises(Stop): p.trial(self.path)
            self.assertFalse(p.writes)
            self.assertFalse(self.path.exists())

    def test_real_observation_state_machine_and_rollback(self):
        for brand,before in (("Xiaomi","4"),("OPPO","null"),("vivo","1")):
            p=Android(brand,before)
            p.two_rounds()
            path=self.path.with_name(brand+".json")
            with patch("builtins.input",side_effect=["MENU","KEEP"]):
                p.trial(path)
            self.assertEqual(p.vals[POWER],"5")
            self.assertEqual(len(p.writes),1)
            if os.name=="posix": self.assertEqual(path.stat().st_mode & 0o077,0)
            p.role,p.selected,p.vals[VOICE]=TWO,B,B
            p.restore(path)
            p.restore(path)
            self.assertEqual(len(p.writes),2)
            self.assertEqual(p.vals[POWER],before)
            self.assertEqual((p.role,p.selected,p.vals[VOICE]),(TWO,B,B))
            self.assertEqual("delete" in p.writes[-1],before=="null")

    def test_cancel_or_interrupt(self):
        for i,reply in enumerate(("",EOFError(),KeyboardInterrupt())):
            p=Android()
            p.two_rounds()
            with patch("builtins.input",side_effect=["MENU",reply]):
                try:
                    p.trial(self.path.with_name(str(i)))
                except (EOFError,KeyboardInterrupt):
                    pass
            self.assertEqual(p.vals[POWER],"4")
            self.assertEqual(len(p.writes),2)

    def test_missed_session_or_ignored_setting(self):
        for i,policy in enumerate((None,"GO_TO_VOICE_ASSIST")):
            p=Android()
            p.policy=policy
            with patch("builtins.input",return_value="MENU"), patch("assistkeep.time.monotonic",side_effect=[0,46]):
                with self.assertRaises(Stop): p.trial(self.path.with_name(str(i)))
            self.assertEqual(p.vals[POWER],"4")
            self.assertEqual(len(p.writes),2)

    def test_stale_backup_rejected(self):
        p=Android()
        p.two_rounds()
        with patch("builtins.input",side_effect=["MENU","KEEP"]):
            p.trial(self.path)
        p.boot="new firmware"
        with self.assertRaises(Stop): p.restore(self.path)
        p.boot="test build"
        p.info=replace(p.info,model="different")
        with self.assertRaises(Stop): p.restore(self.path)
        p.info=replace(p.info,model="example_model")
        p.vals[POWER]="1"
        with self.assertRaises(Stop): p.restore(self.path)
        p.vals[POWER]="5"
        record=json.loads(self.path.read_text())
        record["before"]="4; id"
        self.path.write_text(json.dumps(record))
        with self.assertRaises(Stop): p.restore(self.path)
        self.assertEqual(len(p.writes),1)

    def test_change_during_prompt_and_existing_backup(self):
        p=Android()
        def switch(_):
            p.selected,p.role,p.vals[VOICE]=B,TWO,B
            return "MENU"
        with patch("builtins.input",side_effect=switch):
            with self.assertRaises(Stop): p.trial(self.path)
            with self.assertRaises(FileExistsError): p.trial(self.path)
        self.assertEqual(p.writes,[])

    def test_report_redaction(self):
        p=Android()
        p.shortcut="a.private.app"
        for value in (json.dumps(p.probe().summary()),):
            for private in (p.identity,ONE,"example_model",p.shortcut,p.boot):
                self.assertNotIn(private,value)

    def test_guided_switch_and_return(self):
        for brand in ("Xiaomi","OPPO","vivo"):
            p=Android(brand,"5")
            p.visible=[False,True,False,False,True,False,False]*3
            choices=iter([(TWO,B),(ONE,A)])
            def switch(_):
                p.role,p.selected=next(choices)
                p.vals[VOICE]=p.selected
            with patch("builtins.input",side_effect=switch):
                p.verify_switch()
            self.assertFalse(p.visible)
            self.assertFalse(p.writes)
            self.assertEqual(p.selected,A)

    def test_guided_switch_rejects_stale_selection(self):
        p=Android("vivo","5")
        with patch.object(p,"observe"),patch("builtins.input",return_value=""):
            with self.assertRaises(Stop): p.verify_switch()
        self.assertFalse(p.writes)

    def test_disconnect_shows_recovery_instructions(self):
        p=Android()
        with patch.object(p,"observe",side_effect=Stop()),patch.object(p,"restore",side_effect=Stop()), \
                patch("builtins.input",return_value="MENU"):
            with self.assertRaisesRegex(Stop,"restore-power"): p.trial(self.path)
        self.assertEqual(p.vals[POWER],"5")
        p.restore(self.path)
        self.assertEqual(p.vals[POWER],"4")

    def test_text_dump_and_ambiguous_fields(self):
        data="user_id=10\n name=android.app.role.ASSISTANT\n holders="+TWO
        self.assertFalse(dump_holder(data))
        data+="\n user_id=0\n name=android.app.role.ASSISTANT\n holders=["+ONE+"]"
        self.assertEqual(dump_holder(data),ONE)
        self.assertFalse(dump_holder(data+"\n holders="+TWO))
        self.assertFalse(dump_holder(data.replace(ONE,ONE+", "+TWO)))
        self.assertFalse(field("mBound=true\n mBound=false","mBound"))

    def test_nested_session_cannot_replace_system_binding(self):
        p=Android()
        p.bound=False
        p.visible=[True]
        self.assertEqual(p.session(A),(False,True))
        p.bound=True
        p.visible=[True]
        self.assertEqual(p.session(A),(True,True))
        with patch.object(p,"shell",return_value="mComponent="+A+"\nmBound=true\nmBound=false\nmShown=true"):
            self.assertEqual(p.session(A),(False,True))
