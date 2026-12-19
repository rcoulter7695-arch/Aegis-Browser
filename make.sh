set -e
mkdir -p classes120 dex120 ../v120
export PATH="$PWD/android-15:$PATH"
java com.sun.tools.javac.Main -source 8 -target 8 -bootclasspath android-35/android.jar:android-15/core-lambda-stubs.jar -d classes120 BrowserUI.java Tracker.java Quick.java Release.java Main.java AiSites.java PasswordData.java Passwords.java VideoLink.java Shelf.java Bookmarks.java Vault.java Local.java Scan.java -cp zxing.jar
d8 --min-api 28 --lib android-35/android.jar --output dex120 classes120/org/aegis/preview/*.class zxing.jar
aapt2 compile --dir res -o icons.zip
aapt2 link icons.zip -o raw.apk -I android-35/android.jar --manifest AndroidManifest.xml -A assets
zip -qj raw.apk dex120/classes.dex
zipalign -f 4 raw.apk aligned.apk
apksigner sign --ks preview.jks --ks-pass env:PASS --out ../v120/Aevora-1.0.0-rc12-Android.apk aligned.apk
apksigner verify --verbose ../v120/Aevora-1.0.0-rc12-Android.apk
aapt dump badging ../v120/Aevora-1.0.0-rc12-Android.apk | head -10
