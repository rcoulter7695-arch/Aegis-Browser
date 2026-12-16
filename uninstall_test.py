from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from aegis import *
from PyQt6.QtCore import QFile
app=QApplication(['AegisUninstallTest'])
class Sample(QMainWindow):
    uninstall_appimage=Window.uninstall_appimage
w=Sample()
with TemporaryDirectory() as tmp, patch.object(Path,'home',return_value=Path(tmp)):
    home=Path(tmp)
    os.environ["XDG_DATA_HOME"]=str(home/".local/share")
    image=home/'Aegis.AppImage'
    image.write_text('test')
    shortcut=home/'.local/share/applications/aegis.desktop'
    shortcut.parent.mkdir(parents=True)
    shortcut.write_text('Exec='+str(image)+' %u')
    os.environ['APPIMAGE']=str(image)
    with patch.object(QFile,'moveToTrash',return_value=(True,'')) as move:
        with patch.object(QMessageBox,'exec',return_value=QMessageBox.StandardButton.Cancel):
            w.uninstall_appimage()
            assert not move.called
        with patch.object(QMessageBox,'exec',return_value=QMessageBox.StandardButton.Yes):
            w.uninstall_appimage()
            assert [c.args[0] for c in move.call_args_list]==[str(image),str(shortcut)]
            move.reset_mock()
            shortcut.write_text('Exec=/different/path %u')
            w.uninstall_appimage()
            move.assert_called_once_with(str(image))
print('Passed cancellation and uninstall path scope')
