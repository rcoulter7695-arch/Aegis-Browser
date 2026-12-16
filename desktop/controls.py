from aegis import *
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QTimer
import aegis,tempfile
folder=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a: QSettings(folder.name+'/local.ini',QSettings.Format.IniFormat)
app=QApplication(['Aegis'])
w=Window()
w.show()
QTest.qWait(150)
assert not w.windowIcon().isNull()
QTest.keyClick(w,Qt.Key.Key_T,Qt.KeyboardModifier.ControlModifier)
QTest.qWait(350)
print('tabs',w.tabs.count(),flush=True)
assert w.tabs.count()==2
w.prefs.setValue('newtab',False)
w.new()
assert w.view().page().requestedUrl().isEmpty()
w.view().url=lambda:QUrl('https://example.org/')
QInputDialog.getText=lambda *a,**k:('Example',True)
QTest.keyClick(w,Qt.Key.Key_D,Qt.KeyboardModifier.ControlModifier)
assert len(w.saved())==1
def edit():
 d=app.activeModalWidget()
 QInputDialog.getText=lambda *a,**k:('Changed',True)
 QMessageBox.question=lambda *a:QMessageBox.StandardButton.Yes
 for b in d.findChildren(QPushButton):
  if b.text()=='Rename':b.click()
 assert 'Changed' in w.saved().values()
 for b in d.findChildren(QPushButton):
  if b.text()=='Delete':b.click()
 assert not w.saved()
 d.reject()
QTimer.singleShot(50,edit)
w.bookmarks()
w.prefs.setValue('ads',False)
w.apply_settings()
assert w.guard.denies(QUrl('http://example.org/'),QUrl(),'script')
print('OK',flush=True)
w.close()
