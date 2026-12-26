#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$HOME/Android/Sdk}}"
tools="$sdk/build-tools/35.0.0"
jar="$sdk/platforms/android-36/android.jar"
out="$repo/.build/lab-app"
mkdir -p "$out"
rm -rf "$out/classes" "$out/dex"
mkdir -p "$out/classes" "$out/dex"
javac -source 8 -target 8 -classpath "$jar" -d "$out/classes" \
  "$repo/lab-app/src/dev/nx809j/lab/"*.java
mapfile -t classes < <(find "$out/classes" -name '*.class' -type f | sort)
"$tools/d8" --lib "$jar" --min-api 26 --output "$out/dex" "${classes[@]}"
"$tools/aapt2" link -I "$jar" --manifest "$repo/lab-app/AndroidManifest.xml" \
  -o "$out/unsigned.apk"
python3 - "$out/unsigned.apk" "$out/dex/classes.dex" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], "a", compression=zipfile.ZIP_DEFLATED) as apk:
    apk.write(sys.argv[2], "classes.dex")
PY
"$tools/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"
if [ ! -f "$out/debug.jks" ]; then
  keytool -genkeypair -keystore "$out/debug.jks" -storetype JKS -storepass android \
    -keypass android -alias lab-debug -keyalg RSA -keysize 2048 -validity 3650 \
    -dname "CN=NX809J Lab Debug"
fi
"$tools/apksigner" sign --ks "$out/debug.jks" --ks-key-alias lab-debug \
  --ks-pass pass:android --key-pass pass:android --out "$out/nx809j-lab-debug.apk" "$out/aligned.apk"
"$tools/apksigner" verify --verbose "$out/nx809j-lab-debug.apk"
echo "$out/nx809j-lab-debug.apk"
