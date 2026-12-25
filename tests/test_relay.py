"""Run the actual Android shell loop with synthetic commands in a temporary directory."""
from pathlib import Path
import os
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
KSH=shutil.which("mksh") or shutil.which("ksh")

# Only the mock receives event lines from a file. The shipped helper uses a pipe.
FAKE_LOGCAT="""#!/usr/bin/env python3
import sys,time
a=sys.argv
assert '--pid=123' in a and '--uid=1000' in a and a[a.index('-b')+1]=='system'
assert a[a.index('-s')+1]=='KEYLOG_SinglePowerKeyMonitor:V'
assert a[a.index('-e')+1]=='^PowerKey:onLongPress, underWaterCameraStatus = false$'
with open('queue') as f:
    while True:
        line=f.readline()
        if line: print(line,end='',flush=True)
        else: time.sleep(0.025)
"""

FLOCK="""#!/usr/bin/env python3
import fcntl,sys
try:
    fcntl.flock(int(sys.argv[-1]),fcntl.LOCK_UN if '-u' in sys.argv else fcntl.LOCK_NB|fcntl.LOCK_EX)
except BlockingIOError: sys.exit(1)
"""

FAKE_COMMANDS=r"""
id() { echo 2000; }
stat() { echo 2000:700; }
getprop() {
    case "$1" in
        ro.product.manufacturer) echo OPPO ;;
        ro.product.model) echo PMX110 ;;
        ro.build.version.sdk) echo 37 ;;
        ro.build.version.oplusrom) echo V17.0.0 ;;
    esac
}
pm() { echo "package:$PWD/app/base.apk"; }
sha256sum() { printf '%064d  %s\n' 0 "$1"; }
pidof() { echo 123; }
cmd() { cat selected; }
date() { cat clock; }
am() {
    if [ "$1" = get-current-user ]; then echo 0
    elif [ "$*" = "start --user 0 -n dev.assistkeep.guard/.LongPressActivity" ]; then cat selected >>requests
    else echo unexpected >>requests; fi
}
settings() {
    case "$*" in
        *speech_assist_power_wakeup) cat wake ;;
        *power_button_long_press) echo null ;;
        *voice_interaction_service) echo "$(cat active)/.Voice" ;;
        *assistant) echo "$(cat selected)/$(cat selected).Voice" ;;
    esac
}
dumpsys() {
    case "$1" in
        power) echo "  mWakefulness=Awake" ;;
        window) echo "    showing=$(cat locked)" ;;
        voiceinteraction)
            echo "  mComponent=$(cat active)/.Voice"
            echo "  mBound=true mService=example"
            if [ -f visible ]; then echo '   mShown=true'; echo '   mBound=true'; fi ;;
    esac
}
"""

@unittest.skipUnless(os.name=="posix" and KSH,"requires mksh or ksh to test the Android shell loop")
class RelayTest(unittest.TestCase):
    def write(self,name,data,mode=0o600):
        path=self.temp/name
        path.write_text(data,encoding="utf-8")
        path.chmod(mode)

    def run_cmd(self,*args):
        return subprocess.check_output([KSH,str(self.temp/"relay.sh"),*args],cwd=self.temp,
            text=True,timeout=14,env=self.env).strip()

    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.temp=Path(td.name)
        (self.temp/"app").mkdir()
        self.env={**os.environ,"PATH":str(self.temp)+os.pathsep+os.environ["PATH"]}
        for name,value in (("app/base.apk","sample"),("queue",""),("requests",""),("locked","false"),
                           ("clock","1798000000.001"),("selected","example.one"),("active","example.one"),("wake","0")):
            self.write(name,value+"\n" if name in ("selected","active") else value)
        self.write("flock",FLOCK,0o700)
        self.write("setsid","#!/usr/bin/env python3\nimport os,sys\nos.setsid()\nos.execv(sys.argv[1],sys.argv[1:])\n",0o700)
        self.write("logcat",FAKE_LOGCAT,0o700)
        code=(ROOT/"tools"/"coloros.sh").read_text(encoding="utf-8")
        code=code.replace("dir=/data/local/tmp/assistkeep-coloros","dir="+shlex.quote(str(self.temp)))
        code=code.replace("package:/data/app/*/base.apk","package:*/app/base.apk")
        code=code.replace("setsid /system/bin/sh", "setsid "+shlex.quote(KSH))
        self.write("relay.sh",FAKE_COMMANDS+code)

    def send(self,stamp,clock=None,expect=None):
        self.write("clock",clock or stamp)
        with (self.temp/"queue").open("a",encoding="utf-8") as f:
            f.write("         "+stamp+"  123  321 V KEYLOG_SinglePowerKeyMonitor: "
                    "PowerKey:onLongPress, underWaterCameraStatus = false\n")
        end=time.monotonic()+(2 if expect else 0.24)
        while time.monotonic()<end:
            time.sleep(0.04)
            if expect and self.requests()==expect: break
        if expect: self.assertEqual(self.requests(),expect)

    def requests(self):
        return (self.temp/"requests").read_text().splitlines()

    def test_two_assistants_pause_duplicate_lock_and_stop(self):
        self.assertEqual(self.run_cmd("status"),"stopped")
        try:
            self.assertEqual(self.run_cmd("start","0"*64),"running")
            self.assertEqual(self.run_cmd("start","0"*64),"running")
            a,b=["example.one"],["example.one","example.two"]
            self.send("1798000001.009",expect=a)
            self.send("1798000001.029")
            self.send("1798000003.001",clock="1798000005.001")
            self.write("locked","true")
            self.send("1798000007.082")
            self.write("locked","false")
            self.write("wake","1")
            self.send("1798000009.123")
            self.write("wake","0")
            self.write("selected","")
            self.send("1798000011.010")
            self.write("selected","example.two\n")
            self.send("1798000013.012")
            self.write("active","example.two\n")
            self.write("visible","yes")
            self.send("1798000015.120")
            self.assertEqual(self.requests(),a)
            (self.temp/"visible").unlink()
            self.send("1798000017.995",clock="1798000018.002",expect=b)
            self.assertEqual(self.run_cmd("status"),"running")
        finally:
            self.assertEqual(self.run_cmd("stop"),"stopped")
        self.assertEqual(self.run_cmd("status"),"stopped")
        self.send("1798000020.010")
        self.assertEqual(self.requests(),b)
