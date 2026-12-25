#!/usr/bin/env python3
"""Offline release assembly from explicit source files, never from a whole directory."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
NS="{http://schemas.android.com/apk/res/android}"
FILES="""
NOTICE.txt tools/deps.lock tools/deps.py tools/mobile.sh tests/test_mobile.py
licenses/Shizuku-API.txt
app/src/dev/assistkeep/guard/Mobile.java
app/src/dev/assistkeep/guard/SetupActivity.java
app/src/dev/assistkeep/guard/ShellService.java
app/src/dev/assistkeep/guard/ShizukuLink.java
README.md LICENSE SECURITY.md CHANGELOG.md CONTRIBUTING.md
docs/Compatibility.md docs/Brands.md docs/English.md docs/Recovery.md docs/Release.md docs/ReleaseNotes.md
docs/Start.md docs/Panel.md docs/OPPO.md docs/images/assistkeep.svg docs/images/choose.svg docs/images/panel.svg
tools/archive.py tools/assistkeep.py tools/build.sh tools/test.sh tools/coloros.sh
tests/PolicyTest.java tests/test_bridge.py tests/test_receiver.py tests/test_brands.py tests/test_docs.py
tests/test_coloros.py tests/test_relay.py
app/AndroidManifest.xml app/res/drawable/logo.xml app/res/drawable/tile.xml app/res/values/app.xml
app/src/dev/assistkeep/guard/AssistTile.java app/src/dev/assistkeep/guard/CheckReceiver.java
app/src/dev/assistkeep/guard/Guard.java app/src/dev/assistkeep/guard/Policy.java app/src/dev/assistkeep/guard/PanelPlan.java
app/src/dev/assistkeep/guard/StatusActivity.java app/src/dev/assistkeep/guard/LongPressActivity.java
""".split()


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def check_apk(apk,version):
    sdk=os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME","")
    bt=Path(os.environ.get("BUILD_TOOLS",Path(sdk)/"build-tools"/"36.0.0"))
    def run(*args):
        return subprocess.check_output(args,text=True,stderr=subprocess.STDOUT)
    try:
        cert=run("java","-jar",bt/"lib/apksigner.jar","verify","--print-certs",apk)
        info=run(bt/"aapt2","dump","badging",apk)
    except (OSError,subprocess.CalledProcessError):
        raise SystemExit("Cannot verify signed APK. Check JDK and BUILD_TOOLS.")
    if not info.startswith("package: name='dev.assistkeep.guard' ") or "versionName='"+version+"'" not in info:
        raise SystemExit("Wrong package or version.")
    if "launchable-activity:" in info:
        raise SystemExit("Unexpected launcher activity.")
    permissions=set(re.findall(r"^uses-permission[^:]*: name='([^']+)'",info,re.M))
    allowed={"android.permission."+k for k in ("WRITE_SECURE_SETTINGS","RECEIVE_BOOT_COMPLETED","POST_NOTIFICATIONS")}
    allowed.add("moe.shizuku.manager.permission.API_V23")
    if permissions!=allowed:
        raise SystemExit("Unexpected manifest permissions.")
    for line in cert.splitlines():
        if "certificate SHA-256 digest:" in line:
            print(line)


def main():
    p=ArgumentParser()
    p.add_argument("--apk",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    version=ET.parse(ROOT/"app/AndroidManifest.xml").getroot().get(NS+"versionName","")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",version):
        raise SystemExit("Use a numeric version name.")
    check_apk(args.apk,version)
    name="AssistKeep-v"+version
    # Stable URLs via /releases/latest/download/. Keep the version in the extracted folder.
    source=args.out/"AssistKeep.zip"
    binary=args.out/"AssistKeep.apk"
    sums=args.out/"SHA256SUMS"
    args.out.mkdir(parents=True,exist_ok=True)
    if any(args.out.iterdir()):
        raise SystemExit("Use an empty new release directory.")
    contents={}
    for rel in sorted(FILES):
        if Path(rel).is_absolute() or any(part.startswith(".") for part in Path(rel).parts):
            raise SystemExit("Unexpected hidden or absolute path: "+rel)
        path=ROOT/rel
        if path.resolve()!=path or not path.is_file():
            raise SystemExit("Missing file or symlink: "+rel)
        data=path.read_bytes()
        data.decode("utf-8")
        contents[rel]=data
    with ZipFile(source,"x") as z:
        for rel,data in contents.items():
            entry=ZipInfo(name+"/"+rel,(2009,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=(0o100755 if rel.startswith("tools/") else 0o100644)<<16
            z.writestr(entry,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    shutil.copyfile(args.apk,binary)
    sums.write_text("".join(digest(f)+"  "+f.name+"\n" for f in (binary,source)),encoding="ascii")
    print(sums.read_text(encoding="ascii"),end="")


if __name__=="__main__":
    main()
