#!/usr/bin/env bash
# API 36 + JDK 17. The repository never downloads dependencies or signing keys.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-}}"
jar="${ANDROID_JAR:-$sdk/platforms/android-36/android.jar}"
bt="${BUILD_TOOLS:-$sdk/build-tools/36.0.0}"
out="${BUILD_DIR:-$PWD/build}"
mkdir -p "$out"
out=$(cd "$out" && pwd)
tmp=$(mktemp -d "$out/tmp.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
test -r "$jar" && test -x "$bt/aapt2" && test -r "$bt/lib/d8.jar" || {
  echo "Set ANDROID_SDK_ROOT or ANDROID_JAR and BUILD_TOOLS. See README.md." >&2; exit 1; }
mkdir -p "$tmp/classes"
"$bt/aapt2" compile --dir app/res -o "$tmp/res.zip"
"$bt/aapt2" link -I "$jar" --manifest app/AndroidManifest.xml --java "$tmp/gen" -o "$tmp/raw.apk" "$tmp/res.zip"
javac -encoding UTF-8 -g:none --release 8 -classpath "$jar" -d "$tmp/classes" \
    "$tmp/gen/dev/assistkeep/guard/R.java" app/src/dev/assistkeep/guard/*.java
java -cp "$bt/lib/d8.jar" com.android.tools.r8.D8 --min-api 33 --lib "$jar" \
    --output "$tmp" "$tmp"/classes/dev/assistkeep/guard/*.class
python3 - "$tmp" <<'PY'
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import sys
t = Path(sys.argv[1])
with ZipFile(t/'raw.apk','a') as z:
    z.writestr(ZipInfo('classes.dex',(2009,1,1,0,0,0)),(t/'classes.dex').read_bytes(),ZIP_STORED)
PY
"$bt/zipalign" -f 4 "$tmp/raw.apk" "$tmp/aligned.apk"
if [[ -z ${KEYSTORE:-} && -z ${PASSFILE:-} ]]; then
    cp "$tmp/aligned.apk" "$out/AssistKeep-unsigned.apk"
    echo "Unsigned APK: $out/AssistKeep-unsigned.apk"
    exit 0
fi
: "${KEYSTORE:?Missing KEYSTORE}" "${PASSFILE:?Missing PASSFILE}"
signer="$bt/lib/apksigner.jar"
java -jar "$signer" sign --ks "$KEYSTORE" --ks-key-alias "${KEY_ALIAS:-assistkeep}" \
    --ks-pass "file:$PASSFILE" --v4-signing-enabled false --out "$tmp/release.apk" "$tmp/aligned.apk"
java -jar "$signer" verify --verbose --print-certs "$tmp/release.apk"
"$bt/zipalign" -c 4 "$tmp/release.apk"
cp "$tmp/release.apk" "$out/AssistKeep.apk"
echo "Signed APK: $out/AssistKeep.apk"
