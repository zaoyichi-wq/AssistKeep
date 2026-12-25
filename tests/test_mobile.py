"""Run the shared mobile script with fake package manager, role and settings."""
import hashlib
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
JAVA=ROOT/'app/src/dev/assistkeep/guard'
MOCK=r"""
id() { echo "$SHELL_UID"; }
am() { echo "$CURRENT"; }
getprop() {
 case "$1" in
  ro.product.manufacturer) echo HONOR ;;
  ro.product.model) echo BKQ-AN10 ;;
  ro.build.version.sdk) echo "$API" ;;
 esac
}
dumpsys() {
 echo 'Packages:'
 echo '  Package [com.hihonor.magicvoice] (active):'
 echo "    User 0: installed=true enabled=$(cat yoyo) instant=false"
 if [ "$DUPLICATE" = yes ]; then echo '    User 0: installed=true enabled=0 instant=false'; fi
 echo 'Hidden system packages:'
 echo '  Package [com.hihonor.magicvoice] (factory):'
 echo '    User 0: installed=true enabled=0 instant=false'
}
cmd() { cat role; }
pm() {
 case "$1" in
 list) echo package:com.hihonor.magicvoice ;;
 disable-user) echo 3 >yoyo; echo disable >>writes; if [ "$RACE" = yes ]; then echo other >role; fi ;;
 grant) echo grant >>writes ;;
 *) exit 1 ;;
 esac
}
settings() {
 case "$3" in
 get) cat "$5" ;;
 put) echo "$5" >>writes; echo "$6" > "$5" ;;
 *) exit 1 ;;
 esac
}
"""
class MobileTest(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.body=MOCK+(ROOT/'tools/mobile.sh').read_text()
        for k,v in dict(yoyo='0',role='sample.one',assistant='sample.one/.Voice',
                        voice_interaction_service='null',invoke_hivoice_keypress_type='power',
                        power_button_long_press='4',writes='').items():
            (self.root/k).write_text(v)

    def execute(self,op='disable',target='sample.one/sample.one.Voice',**extra):
        env=dict(os.environ,SHELL_UID='2000',CURRENT='0',API='37')
        env.update(extra)
        output=subprocess.check_output(['/bin/sh','-c',self.body,'mobile',op,target],
                                       cwd=self.root,env=env,text=True,timeout=6)
        return output.strip()

    def writes(self):
        return (self.root/'writes').read_text().splitlines()

    def test_read_only_and_refusal(self):
        self.assertEqual(self.execute('check'),'AK_RESULT_READY')
        for args in ({'CURRENT':'10'},{'SHELL_UID':'0'},{'API':'38'},{'op':'other'},
                     {'target':'sample.two/sample.two.Voice'}):
            self.assertNotIn(self.execute(**args),['AK_RESULT_HONOR','AK_RESULT_READY'])
        self.assertEqual(self.writes(),[])

    def test_first_use_repeat_and_switch(self):
        self.assertEqual(self.execute(),'AK_RESULT_HONOR')
        self.assertEqual(self.writes(),['disable','invoke_hivoice_keypress_type','power_button_long_press','voice_interaction_service'])
        self.assertEqual(self.execute(),'AK_RESULT_HONOR')
        self.assertEqual(len(self.writes()),4)
        (self.root/'role').write_text('sample.two')
        (self.root/'assistant').write_text('sample.two/.Voice')
        self.assertEqual(self.execute(),'AK_RESULT_CHANGED')
        self.assertEqual(self.execute('fix','sample.two/sample.two.Voice'),'AK_RESULT_HONOR')
        self.assertEqual(self.writes()[4:],['voice_interaction_service'])
        self.assertEqual(self.execute('grant','sample.two/sample.two.Voice'),'AK_RESULT_GRANTED')
        self.assertEqual(self.writes()[5:],['grant'])
        self.assertEqual((self.root/'voice_interaction_service').read_text().strip(),'sample.two/sample.two.Voice')

    def test_ambiguous_active_package(self):
        self.assertEqual(self.execute(DUPLICATE='yes'),'AK_RESULT_CHANGED')
        self.assertEqual(self.writes(),[])

    def test_fix_and_grant_cannot_disable(self):
        for op in ('fix','grant','start_on','start_off','status','stop','enable','repair'):
            self.assertNotIn(self.execute(op),('AK_RESULT_HONOR','AK_RESULT_GRANTED'))
        self.assertEqual(self.writes(),[])
        (self.root/'yoyo').write_text('3')
        self.assertEqual(self.execute('grant'),'AK_RESULT_CHANGED')
        self.assertEqual(self.writes(),[])

    def test_race_after_yoyo(self):
        self.assertEqual(self.execute(RACE='yes'),'AK_RESULT_CHANGED')
        self.assertEqual(self.writes(),['disable'])

    def test_no_unknown_overwrite(self):
        (self.root/'power_button_long_press').write_text('9')
        self.assertEqual(self.execute(),'AK_RESULT_CHANGED')
        self.assertEqual(self.writes(),[])

    def test_only_internal_controls_no_network(self):
        xml=ET.parse(ROOT/'app/AndroidManifest.xml')
        ns='{http://schemas.android.com/apk/res/android}'
        names={n.get(ns+'name'):n.get(ns+'exported') for n in xml.getroot().find('application')}
        for name in ['.SetupActivity']:
            self.assertEqual(names[name],'false')
        self.assertNotIn('.PairReply',names)
        self.assertFalse((JAVA/'Wireless.java').exists())
        self.assertIn('Mobile.script(',(JAVA/'ShellService.java').read_text())
        self.assertIn('adb_wifi_enabled',(JAVA/'SetupActivity.java').read_text())
        service=(JAVA/'ShellService.java').read_text()
        self.assertIn('owner(getCallingUid())',service)
        self.assertIn('in.enforceInterface(NAME)',service)
        self.assertIn('.daemon(false)',(JAVA/'ShizukuLink.java').read_text())

    def test_oppo_local_restore_and_reboot(self):
        tools=ROOT/'tools'
        relay=(tools/'coloros.sh').read_bytes()
        digest=hashlib.sha256(relay).hexdigest()
        folder=self.root/'mobile'
        # Substitute only the Android system commands and private directory.
        self.body=self.body.replace('/data/local/tmp/assistkeep-coloros',str(folder))
        self.body=self.body.replace('/system/bin/sh "$dir/relay.sh"', 'fake_relay')
        self.body=self.body.replace('RELAY_SHA256',digest).replace('# INSERT_RELAY',relay.decode().rstrip('\n'))
        self.body=self.body.replace('set -f',r'''
getprop() {
 case "$1" in
  ro.product.manufacturer) echo OPPO ;;
  ro.product.model) echo PMX110 ;;
  ro.build.version.sdk) echo 37 ;;
  ro.build.version.oplusrom) echo V17.0.0 ;;
 esac
}
stat() { echo 2000:700; }
flock() { [ "$LOCKED" != yes ]; }
pm() {
 if [ "$1" = path ]; then echo package:/data/app/guard/base.apk
 else echo package:com.heytap.speechassist; fi
}
sha256sum() {
 if [ "$1" = relay.sh ]; then python3 -c 'import hashlib;print(hashlib.sha256(open("relay.sh","rb").read()).hexdigest())'
 else printf '%064d  %s\n' 0 "$1"; fi
}
fake_relay() {
 case "$1" in
  status) cat state ;;
  start) if [ "$FAIL" != yes ]; then echo running >state; fi; cat state ;;
  stop) echo stopped >state; cat state ;;
 esac
}
set -f''',1)
        folder.mkdir()
        for k,v in dict(role='sample.one',assistant='sample.one/.Voice',
                voice_interaction_service='sample.one/.Voice',power_button_long_press='5',
                speech_assist_power_wakeup='1',state='stopped').items():
            for d in (self.root,folder):
                (d/k).write_text(v)
        self.assertEqual(self.execute('status'),'AK_RESULT_IDLE')
        self.assertFalse((folder/'relay.sh').exists())
        self.assertEqual(self.execute('stop'),'AK_RESULT_OTHER')
        self.assertEqual(self.execute('start_off'),'AK_RESULT_CHANGED')
        self.assertEqual(self.execute('start_on'),'AK_RESULT_OPPO')
        self.assertEqual(self.execute('status'),'AK_RESULT_SAVED')
        (folder/'ready').touch()
        (folder/'lock').touch()
        self.assertEqual(self.execute('status',LOCKED='yes'),'AK_RESULT_RUNNING')
        self.assertEqual((folder/'relay.sh').read_bytes(),relay)
        self.assertEqual((folder/'speech_assist_power_wakeup').read_text().strip(),'0')
        (folder/'state').write_text('stopped')
        self.assertEqual(self.execute('start_off'),'AK_RESULT_OPPO')
        self.assertEqual(self.execute('stop'),'AK_RESULT_STOPPED')
        self.assertEqual((folder/'speech_assist_power_wakeup').read_text().strip(),'1')
        self.assertEqual(self.execute('status',LOCKED='yes'),'AK_RESULT_DESKTOP')
        self.assertEqual(self.execute('status'),'AK_RESULT_IDLE')
        self.assertEqual(self.execute('start_on',FAIL='yes'),'AK_RESULT_FAILED')
        self.assertEqual((folder/'speech_assist_power_wakeup').read_text().strip(),'1')
