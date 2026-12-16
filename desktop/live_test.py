from aegis import *
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
import tempfile,aegis
app=QApplication(['Aegis'])
temp=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *args:QSettings(temp.name+'/prefs.ini',QSettings.Format.IniFormat)
w=Window(QUrl('https://www.youtube.com/watch?v=jNQXAC9IVRw'))
w.show()
w.view().page().loadingChanged.connect(lambda event:print(event.status(),event.errorString(),flush=True))
def check():
    w.view().page().runJavaScript('[document.title,!!document.querySelector("video"),!!window.__aegisVideo062]',lambda x:print(x,flush=True))
QTimer.singleShot(11500,check)
QTimer.singleShot(13000,w.close)
app.exec()
