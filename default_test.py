import os,tempfile,subprocess,sys
from pathlib import Path
from features import Features,QMessageBox
with tempfile.TemporaryDirectory() as tmp:
    for key in ('HOME','XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME'):
        folder=Path(tmp)/key
        folder.mkdir()
        os.environ[key]=str(folder)
    for key in ('KDE_FULL_SESSION','KDE_SESSION_VERSION','XDG_CURRENT_DESKTOP','DESKTOP_SESSION','DBUS_SESSION_BUS_ADDRESS','DISPLAY','WAYLAND_DISPLAY'):
        os.environ.pop(key,None)
    os.environ['APPIMAGE']=sys.executable
    QMessageBox.information=lambda *a:print(a[-1])
    def fail(*a):raise RuntimeError(a[-1])
    QMessageBox.warning=fail
    Features.linux_default(None)
    for scheme in ('http','https'):
        assert subprocess.check_output(['xdg-mime','query','default','x-scheme-handler/'+scheme]).strip()==b'aegis.desktop'
    print('Isolated default registration passed')
