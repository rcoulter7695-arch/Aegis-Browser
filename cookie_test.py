from aegis import *
from PyQt6.QtNetwork import QNetworkCookie
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QStandardPaths
import tempfile
testdir=tempfile.TemporaryDirectory()
import os
for key in ("XDG_DATA_HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME"): os.environ[key]=testdir.name
QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,testdir.name)
import aegis
def isolated(*args):return QSettings(testdir.name+'/prefs.ini',QSettings.Format.IniFormat)
aegis.QSettings=isolated
app=QApplication(['Aegis'])
prefs=isolated()
import os
prefs.setValue("memoryDefault080",True)
prefs.setValue("remember",os.getenv("TEST_SAVED")=="1")
prefs.setValue('startup',False)
w=Window()
w.show()
for i in range(40):
 c=QNetworkCookie(('fixture'+str(i)).encode(),b'test')
 c.setPath('/')
 w.jar.setCookie(c,QUrl('https://session.invalid/'))
QTest.qWait(600)
print(len(w.cookies),flush=True)
def inner():
 d=app.activeModalWidget()
 print(d.windowTitle(),d.findChild(QListWidget).count(),flush=True)
 rows=d.findChild(QListWidget)
 assert rows.count()==40-i
 rows.setCurrentRow(0)
 next(b for b in d.findChildren(QPushButton) if b.text()=='Delete selected').click()
 QTest.qWait(400)
 next(b for b in d.findChildren(QPushButton) if b.text()=='Refresh').click()
 assert rows.count()==39-i,rows.count()
 d.reject()
def outer():
 d=app.activeModalWidget()
 QTimer.singleShot(200,inner)
 next(b for b in d.findChildren(QPushButton) if b.text().startswith('Privacy')).click()
 d.reject()
for i in range(3):
 QTimer.singleShot(150,outer)
 w.settings_dialog()
w.close()
QTimer.singleShot(100,app.quit)
app.exec()
print('Passed')
