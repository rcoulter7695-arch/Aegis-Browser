import os,tempfile
from aegis import *
from PyQt6.QtCore import QTimer
app=QApplication(['Aegis'])
tmp=tempfile.TemporaryDirectory()
QSettings.setDefaultFormat(QSettings.Format.IniFormat)
QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,tmp.name)
QSettings('Aegis','Browser').setValue('startup',False)
w=Window()
w.saved=lambda:{'https://example.org/'+str(i):label for i,label in enumerate(['Mail','News','Work calendar','Recipes','Project notes'])}
w.refresh_shelf()
w.resize(1280,650)
w.new(False)
w.show()
w.tabs.setTabText(0,'Work calendar')
w.tabs.setTabText(1,'Project notes')
w.address.setText('https://example.org/')
w.bump(16)
def settle():
    for _ in range(5):app.processEvents()
settle()
def report():
    print('bar shelf tabs status viewport',w.bar.height(),w.shelf.height(),w.tabs.tabBar().height(),w.statusBar().height() if w.statusBar().isVisible() else 0,w.view().height())
report()
if os.getenv('CAPTURE'):
    from PyQt6.QtCore import QPoint
    w.grab().copy(0,0,w.width(),w.view().mapTo(w,QPoint(0,0)).y()).save(os.environ['CAPTURE'])
assert w.shelf.isHidden() and w.statusBar().isHidden()
assert w.tabs.row.y()<w.bar.y() and w.address.width()>600
active=w.view()
w.tabs.tabBar().moveTab(1,0)
assert w.tabs.currentIndex()==0 and w.view() is active
w.tabs.tabBar().setCurrentIndex(1)
assert w.view() is not active
w.remove(1)
assert w.tabs.count()==1 and w.view() is active
w.toggle_shelf()
settle()
assert w.shelf.isVisible()
w.toggle_shelf()
w.statusBar().showMessage('Notice')
assert w.statusBar().isVisible()
w.statusBar().clearMessage()
assert w.statusBar().isHidden()
w.prefs.setValue('newtab',False)
w.tabs.plus.click()
assert w.tabs.count()==2
for _ in range(12):w.new(False)
w.resize(900,540)
settle()
assert w.tabs.plus.isVisible() and w.tabs.plus.mapTo(w,w.tabs.plus.rect().center()).x()<900
assert w.tabs.currentIndex()==w.tabs.tabBar().currentIndex()
print('Compact layout, add, move, select, close, shelf, alerts and overflow passed')
w.close()
