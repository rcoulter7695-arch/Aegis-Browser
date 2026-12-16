from aegis import *
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QPoint
import tempfile
import aegis
folder=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a:QSettings(folder.name+'/prefs.ini',QSettings.Format.IniFormat)
app=QApplication(['Aegis'])
aegis.QSettings().setValue('startup',False)
w=Window()
w.resize(1000,700)
w.show()
v=w.new(False)
base=Page.acceptNavigationRequest
Page.acceptNavigationRequest=lambda p,u,k,m:True if p is v.page() and u.scheme()=='data' else base(p,u,k,m)
from PyQt6.QtCore import QTimer
v.setHtml('<title>My Fixture</title><p>rain Rain cloud</p>',QUrl('https://example.org/'))
QTest.qWait(800)
w.begin_find()
w.term.setText('rain')
QTest.qWait(400)
print(w.matches.text(),flush=True)
assert 'of 2' in w.matches.text()
w.case.setChecked(True)
QTest.qWait(400)
assert 'of 1' in w.matches.text()
w.escape()
assert w.findbar.isHidden()
w.tabs.setCurrentIndex(0)
def pick():
    d=app.activeModalWidget()
    d.findChild(QLineEdit).setText('fixture')
    d.findChild(QLineEdit).returnPressed.emit()
QTimer.singleShot(100,pick)
w.tab_search()
assert w.view()==v
w.prefs.setValue('unshield','example.org')
w.prefs.setValue('denyCookies','example.org')
def clear():
    d=app.activeModalWidget()
    assert d.findChild(QListWidget).count()==1
    next(b for b in d.findChildren(QPushButton) if b.text()=='Remove selected').click()
    d.reject()
QTimer.singleShot(100,clear)
w.exceptions_dialog()
assert not w.guard.exceptions and not w.prefs.value('denyCookies')
w.close()
QTest.qWait(200)
print('Page search, case, Escape, tab selection and Shield reset passed')
