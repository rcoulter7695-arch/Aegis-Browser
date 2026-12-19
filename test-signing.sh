#!/bin/sh
set -eu
here=$PWD
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
cd "$t"
mkdir -p desktop win AppDir/usr/app assets
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out test.pem 2>/dev/null
python3 "$here/publish.py" configure Example/Aevora test.pem
for n in x86_64.AppImage Windows-x64.exe Android.apk;do printf fixture >"Aevora-1.0.0-$n";done
python3 "$here/publish.py" sign test.pem . 1.0.0 33
PYTHONPATH="$here/desktop${PYTHONPATH:+:$PYTHONPATH}" python3 "$here/check_release.py" "$t"
if test -f "$here/android-35/android.jar" && test -f "$here/classes130/org/aegis/preview/Release.class"; then
 cp="$here/android-35/android.jar:$here/classes130"
 java com.sun.tools.javac.Main -cp "$cp" -d . "$here/ReleaseTest.java"
 java -cp ".:$cp" org.aegis.preview.ReleaseTest
else
 echo "Android JVM test skipped. Stage the SDK and compile Android first."
fi
