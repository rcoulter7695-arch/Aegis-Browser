from aegis import *
from PyQt6.QtWidgets import QComboBox
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
from tempfile import TemporaryDirectory
import aegis
temp=TemporaryDirectory()
app=QApplication(['StartupTest'])
def isolated(*args):return QSettings(temp.name+'/prefs.ini',QSettings.Format.IniFormat)
aegis.QSettings=isolated
isolated().setValue('startup',False)
isolated().setValue('startupWindow','Full screen')
w=Window()
w.show_startup()
w.activateWindow()
QTest.qWait(300)
assert w.isMaximized() and not w.isFullScreen()
QTest.keyClick(w,Qt.Key.Key_F11)
QTest.qWait(100)
assert w.isFullScreen() and w.exit_full.isVisible()
QTest.keyClick(w,Qt.Key.Key_Escape)
QTest.qWait(100)
assert w.isMaximized() and not w.exit_full.isVisible()
QTest.keyClick(w,Qt.Key.Key_F11)
QTest.qWait(100)
assert w.isFullScreen()
QTest.keyClick(w,Qt.Key.Key_F11)
QTest.qWait(150)
assert w.isMaximized() and not w.isFullScreen()
def save():
    d=app.activeModalWidget()
    d.findChild(QComboBox,'startupWindow').setCurrentText('Windowed')
    d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
QTimer.singleShot(80,save)
w.settings_dialog()
assert isolated().value('startupWindow')=='Windowed'
w2=Window()
w2.show_startup()
assert not w2.isFullScreen() and not w2.isMaximized()
w2.close()
w.close()
QTimer.singleShot(100,app.quit)
app.exec()
print('F11, Save and startup with a new window passed')
