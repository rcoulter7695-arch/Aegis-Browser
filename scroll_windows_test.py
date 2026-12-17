"""Run in a temporary test profile using the staged Linux Qt runtime."""
from aegis import *
import aegis
from PyQt6.QtCore import QTimer,QPoint,QPointF
from PyQt6.QtGui import QWheelEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QScrollArea
from tempfile import TemporaryDirectory
temp=TemporaryDirectory()
app=QApplication(['AevoraScrollTest'])
def isolated(*args):return QSettings(temp.name+'/prefs.ini',QSettings.Format.IniFormat)
aegis.QSettings=isolated
isolated().setValue('startup',False)
w=Window()
w.show()
class WindowsLayout:
    name='nt'
    def __getattr__(self,key):return getattr(os,key)
aegis.os=WindowsLayout()
def check():
    d=app.activeModalWidget()
    assert d.screen().availableGeometry().contains(d.frameGeometry())
    d.resize(450,330)
    QTest.qWait(80)
    scroll=d.findChild(QScrollArea)
    bar=scroll.verticalScrollBar()
    zoom=d.findChild(QSpinBox)
    before=zoom.value()
    bar.setValue(0)
    pos=zoom.rect().center()
    event=QWheelEvent(QPointF(pos),QPointF(zoom.mapToGlobal(pos)),QPoint(),QPoint(0,-120),Qt.MouseButton.NoButton,Qt.KeyboardModifier.NoModifier,Qt.ScrollPhase.ScrollUpdate,False)
    app.sendEvent(zoom,event)
    assert zoom.value()==before
    footer=d.findChild(QDialogButtonBox)
    bar.setValue(bar.maximum())
    QTest.qWait(80)
    for title in ['About Aevora','Make Aevora my default browser…']:
        b=next(x for x in d.findChildren(QPushButton) if x.text()==title)
        assert not b.visibleRegion().isEmpty(),title
    assert all(not x.visibleRegion().isEmpty() for x in footer.buttons())
    print('Windows controls, wheel zoom and fixed footer passed',flush=True)
    footer.button(QDialogButtonBox.StandardButton.Cancel).click()
QTimer.singleShot(150,check)
w.settings_dialog()
w.close()
QTimer.singleShot(200,app.quit)
app.exec()
