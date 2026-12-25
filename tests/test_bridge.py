"""Synthetic services only. No device, network or account needed."""
import pathlib
import sys
import unittest
from dataclasses import replace
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from assistkeep import Bridge, Choice, Device, Stop, KEY, POWER, VOICE, YO, BIND, normalize, service_list

ONE = "org.example.first"
TWO = "org.example.second"
A = ONE + "/" + ONE + ".Voice"
B = TWO + "/" + TWO + ".Voice"
NORMAL = Device("HONOR","BKQ-AN10","37","0",True,"3")


def service(pkg=ONE, name=".Voice", enabled=True, exported=True, permission=BIND):
    return f"""  Service #0:
    priority=0
    ServiceInfo:
      name={name}
      packageName={pkg}
      enabled={str(enabled).lower()} exported={str(exported).lower()} directBootAware=false
      permission={permission}
      ApplicationInfo:
        name={pkg}.NotTheService
        enabled=true
    """


class MockPhone(Bridge):
    def __init__(self):
        self.identity="synthetic"
        self.info=NORMAL
        self.role=ONE
        self.selected=ONE+"/.Voice"
        self.vals={VOICE:A,KEY:"none",POWER:"5"}
        self.dump=service()+service(TWO)
        self.writes=[]

    def shell(self,cmd):
        if cmd.startswith("getprop ro.serialno"):
            d=self.info
            return "\n".join(("synthetic",d.brand,d.model,d.sdk,d.user))
        if cmd.startswith("pm list packages -s"):
            return "package:"+YO if self.info.system_yoyo else ""
        if cmd.startswith("dumpsys package "):
            return "User 0: installed=true enabled="+self.info.enabled
        if cmd.startswith("cmd role get"):
            return self.role
        if cmd.startswith("cmd package query-services"):
            return self.dump
        if cmd=="settings --user 0 get secure assistant":
            return self.selected
        if cmd.startswith("settings --user 0 get secure "+VOICE):
            return "\n".join((self.vals[VOICE],self.vals[KEY],self.vals[POWER],"END")).strip()
        if cmd.startswith("dumpsys voiceinteraction"):
            return "mComponent="+self.vals[VOICE]+"\nmBound=true\nmLongPressOnPowerBehavior=LONG_PRESS_POWER_ASSISTANT"
        if cmd=="pm disable-user --user 0 "+YO:
            self.writes.append(cmd)
            self.info=replace(self.info,enabled="3")
            return ""
        if cmd.startswith("settings --user 0 put "):
            self.writes.append(cmd)
            key,value=cmd.split()[-2:]
            assert key in self.vals
            self.vals[key]=value
            return ""
        raise AssertionError("Unexpected command: "+cmd)


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.p=MockPhone()
        sleep=patch("assistkeep.time.sleep")
        output=patch("builtins.print")
        sleep.start()
        output.start()
        self.addCleanup(sleep.stop)
        self.addCleanup(output.stop)

    def test_already_ok_is_idempotent(self):
        self.assertTrue(self.p.repair())
        self.assertEqual(self.p.writes,[])

    def test_switch_and_reverse(self):
        for role,target in ((TWO,B),(ONE,A),(TWO,B)):
            self.p.role=role
            self.p.selected=target
            self.assertTrue(self.p.repair())
            self.assertEqual(self.p.vals[VOICE],target)
        self.assertEqual(len(self.p.writes),3)
        self.assertTrue(all(VOICE in c for c in self.p.writes))

    def test_ota_settings_reset(self):
        self.p.info=replace(NORMAL,enabled="0")
        self.p.vals={VOICE:YO+"/.Old",KEY:"power",POWER:"null"}
        self.assertTrue(self.p.repair())
        self.assertEqual(self.p.writes[0],"pm disable-user --user 0 "+YO)
        self.assertEqual(self.p.vals,{VOICE:A,KEY:"none",POWER:"5"})

    def test_no_selection_does_not_prevent_disabling(self):
        self.p.info=replace(NORMAL,enabled="1")
        self.p.role,self.p.selected="","null"
        with self.assertRaises(Stop): self.p.repair()
        self.assertEqual(self.p.writes,["pm disable-user --user 0 "+YO])

    def test_unsupported_activity_empty_and_mismatched_role(self):
        for role,selection in ((ONE,ONE+"/.Activity"),(ONE,""),(TWO,A),(YO,YO+"/.Voice"),(ONE+"\n"+TWO,A)):
            self.p.role,self.p.selected=role,selection
            with self.assertRaises(Stop): self.p.repair()
        self.assertFalse(self.p.writes)

    def test_ambiguous_and_injected_components(self):
        for x in ("","null","a.b/a.b.C;id","a.b/","a.b//.C","a.b/.C\n","a.b/$(id)"):
            self.assertEqual(normalize(x),"")
        self.assertEqual(normalize("org.a/.Inner$Voice"),"org.a/org.a.Inner$Voice")

    def test_permission_and_enabled_state(self):
        for dump in (service(enabled=False),service(exported=False),service(permission="none"),service(YO)):
            self.assertEqual(service_list(dump),set())
        self.assertEqual(service_list(service()+service(TWO)),{A,B})

    def test_identity_change_and_unsupported_platform(self):
        for d in (replace(NORMAL,brand="Other"),replace(NORMAL,model="Other"),
                  replace(NORMAL,user="10"),replace(NORMAL,system_yoyo=False),
                  replace(NORMAL,enabled="?"),replace(NORMAL,sdk="36")):
            self.p.info=d
            with self.assertRaises(Stop): self.p.repair()
        self.p.identity="changed"
        self.p.info=NORMAL
        with self.assertRaises(Stop): self.p.repair()
        self.assertFalse(self.p.writes)

    def test_major_update_stops_route_only(self):
        self.p.info=replace(NORMAL,sdk="38",enabled="0")
        with self.assertRaises(Stop): self.p.repair()
        self.assertEqual(self.p.writes,["pm disable-user --user 0 "+YO])

    def test_changed_during_repair(self):
        old=self.p.choice()
        self.p.role,self.p.selected=TWO,B
        with self.assertRaises(Stop): self.p.write_setting("secure",VOICE,A,old)
        self.assertFalse(self.p.writes)

    def test_preserve_unknown_gesture(self):
        self.p.vals[POWER]="1"
        with self.assertRaises(Stop): self.p.repair()
        self.assertFalse(self.p.writes)

    def test_no_writes_to_assistant_role(self):
        c=self.p.choice()
        with self.assertRaises(Stop): self.p.write_setting("secure","assistant",B,c)
        with self.assertRaises(Stop): self.p.write_setting("secure",VOICE,B,c)
        self.assertFalse(self.p.writes)

    def test_service_class_update(self):
        self.p.selected=ONE+"/.Updated"
        self.p.dump=service(ONE,".Updated")
        self.assertTrue(self.p.repair())
        self.assertEqual(self.p.vals[VOICE],ONE+"/"+ONE+".Updated")

    def test_unbound_and_empty(self):
        self.p.vals[VOICE]=""
        self.assertTrue(self.p.repair())
        self.assertEqual(self.p.vals[VOICE],A)

    def test_check_prints_original_settings_before_repair(self):
        self.p.info=replace(NORMAL,enabled="0")
        self.p.vals.update({KEY:"power",POWER:"null"})
        with patch("builtins.print") as lines:
            self.assertFalse(self.p.report())
            lines.assert_any_call("原值　YOYO=0　专用入口=power　长按=null")
            self.assertIn("repair --apply",str(lines.call_args_list))
        self.assertFalse(self.p.writes)

    def test_check_does_not_suggest_repair_for_unknown_keys(self):
        self.p.vals[POWER]="12"
        with patch("builtins.print") as lines:
            self.assertFalse(self.p.report())
            lines.assert_any_call("未识别的按键设置，请保留原值。")
            self.assertNotIn("--apply",str(lines.call_args_list))
        self.assertFalse(self.p.writes)

    def test_no_repair_hint_for_unbound_service_with_correct_settings(self):
        with patch.object(self.p,"runtime",return_value=(A,False,True)),patch("builtins.print") as lines:
            self.assertFalse(self.p.report())
            self.assertNotIn("--apply",str(lines.call_args_list))
        self.assertFalse(self.p.writes)
