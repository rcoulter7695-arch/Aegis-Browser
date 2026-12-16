export XDG_DATA_HOME=$PWD/temp070/data XDG_CONFIG_HOME=$PWD/temp070/config XDG_CACHE_HOME=$PWD/temp070/cache
export HOME=$PWD/temp070 QT_QPA_PLATFORM=offscreen QT_PLUGIN_PATH=$PWD/AppDir/usr/app/PyQt6/Qt6/plugins QTWEBENGINEPROCESS_PATH=$PWD/AppDir/usr/app/PyQt6/Qt6/libexec/QtWebEngineProcess
mkdir -p "$HOME"
for mode in write read;do AppDir/usr/bin/python3.12 -I -S -B persist070.py $mode 2>&1|grep -Ei "persistent|passed|assertion|cookies|database";python3 - <<'PY'
import pathlib,sqlite3
for p in pathlib.Path('temp070').rglob('Cookies'):
 print(p,sqlite3.connect(str(p)).execute("select host_key,name from cookies").fetchall())
PY
done
