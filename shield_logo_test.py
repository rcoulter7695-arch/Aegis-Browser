import os,tempfile
from aegis import *
from PyQt6.QtCore import QTimer
app=QApplication(['Aevora'])
tmp=tempfile.TemporaryDirectory()
QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,tmp.name)
QSettings('Aevora','Browser').setValue('startup',False)
w=Window()
w.resize(1440,800)
w.show()
app.processEvents()
b=w.badge
assert not b.icon().isNull() and b.icon().cacheKey()==w.windowIcon().cacheKey()
assert b.accessibleName()=='Aevora Shield'
w.guard.enabled=True
w.count=0
w.bump(42)
app.processEvents()
assert b.text()=='42'
if os.getenv('AEGIS_TOOLBAR_CAPTURE'):
    t=b.parentWidget()
    t.grab().save(os.environ['AEGIS_TOOLBAR_CAPTURE'])
w.guard.enabled=False
w.bump(0)
assert b.text()=='Filters off' and not b.icon().isNull()
from PyQt6.QtWidgets import QDialog
opened=[]
def inspect_panel():
    d=app.activeModalWidget()
    if isinstance(d,QDialog):
        opened.append(d.windowTitle())
        d.reject()
QTimer.singleShot(60,inspect_panel)
b.click()
assert opened==['Aevora Shield']
print('Shield panel opened')
print('Shield logo, accessible name, count and off state passed')
w.close()
