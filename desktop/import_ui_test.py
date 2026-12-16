from aegis import *
import aegis,importer
from pathlib import Path
from tempfile import TemporaryDirectory
from PyQt6.QtCore import QTimer
app=QApplication(['Aegis'])
tmp=TemporaryDirectory()
path=Path(tmp.name)/'Bookmarks'
def write(names):
    path.write_text(json.dumps({'roots':{'toolbar':{'children':[{'type':'url','url':'https://'+n+'.example','name':n} for n in names]}}}))
write(['one'])
importer.profiles=lambda:{path:'Brave • Default'}
aegis.QSettings=lambda *args:QSettings(tmp.name+'/prefs.ini',QSettings.Format.IniFormat)
aegis.QSettings.Status=QSettings.Status
QMessageBox.information=lambda *args:None
w=Window(importer.web_url('http://example.com/test'))
assert w.view().page().requestedUrl().toString()=='https://example.com/test'
def choose():
    d=app.activeModalWidget()
    d.findChild(QListWidget).item(0).setCheckState(Qt.CheckState.Checked)
    d.findChild(QCheckBox).setChecked(True)
    next(b for b in d.findChildren(QPushButton) if b.text()=='Import selected').click()
QTimer.singleShot(5,choose)
w.import_dialog()
assert list(w.saved().values())==['one']
w.prefs.setValue('marks','{}')
write(['one','two'])
w.auto_import()
assert list(w.saved().values())==['two']
def stop():
    d=app.activeModalWidget()
    next(b for b in d.findChildren(QPushButton) if b.text()=='Stop automatic imports').click()
QTimer.singleShot(5,stop)
w.import_dialog()
write(['three'])
w.auto_import()
assert list(w.saved().values())==['two']
w.show()
QTimer.singleShot(100,w.close)
app.exec()
print('Controls, external link, auto-import and opt-out passed')
