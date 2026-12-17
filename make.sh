set -e
mkdir -p classes110 dex110 ../v110
export PATH="$PWD/android-15:$PATH"
java com.sun.tools.javac.Main -source 8 -target 8 -bootclasspath android-35/android.jar:android-15/core-lambda-stubs.jar -d classes110 BrowserUI.java Tracker.java Quick.java Release.java Main.java AiSites.java PasswordData.java Passwords.java VideoLink.java Shelf.java Bookmarks.java Vault.java Local.java Scan.java -cp zxing.jar
d8 --min-api 28 --lib android-35/android.jar --output dex110 classes110/org/aegis/preview/*.class zxing.jar
aapt2 compile --dir res -o icons.zip
aapt2 link icons.zip -o raw.apk -I android-35/android.jar --manifest AndroidManifest.xml -A assets
zip -qj raw.apk dex110/classes.dex
zipalign -f 4 raw.apk aligned.apk
apksigner sign --ks preview.jks --ks-pass env:PASS --out ../v110/Aevora-1.0.0-rc11-Android.apk aligned.apk
apksigner verify --verbose ../v110/Aevora-1.0.0-rc11-Android.apk
aapt dump badging ../v110/Aevora-1.0.0-rc11-Android.apk | head -10
