from aegis import *
import aegis,tempfile
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtGui import QFont
folder=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a: QSettings(folder.name+'/local.ini',QSettings.Format.IniFormat)
app=QApplication(['Aegis'])
app.setFont(QFont('DejaVu Sans',10))
aegis.QSettings().setValue('startup',False)
w=Window()
w.show()
marks={'https://'+key:name for key,name in [
 ('duckduckgo.com/','DuckDuckGo'),('endeavouros.com/','EndeavourOS'),('github.com/','GitHub'),('docs.godotengine.org/en/stable/','Godot Engine documentation'),('reddit.com/r/linux/'+'topics/'*22,'Linux community on Reddit'),('moewalls.com/category/others/','Live wallpapers • MoeWalls'),('wiki.archlinux.org/title/Desktop_environment','Arch Linux • A complete guide to desktop environments, window managers and custom themes'),('music.youtube.com/','YouTube Music')]}
w.store_marks(marks)
QTest.qWait(120)
QTest.keyClick(w,Qt.Key.Key_B,Qt.KeyboardModifier.ControlModifier|Qt.KeyboardModifier.ShiftModifier)
assert w.shelf.isVisible()
button=next(b for b in w.findChildren(QPushButton) if b.property('command')=='Bookmarks')
assert button.menu() is w.bmenu
def capture_menu():
    w.bmenu.grab().save('menu.png')
    assert any('manager' in a.text() for a in w.bmenu.actions())
    w.bmenu.close()
QTimer.singleShot(150,capture_menu)
button.showMenu()
def manager():
    d=app.activeModalWidget()
    items=d.findChild(QListWidget)
    search=d.findChild(QLineEdit)
    assert items.count()==len(marks)
    assert items.horizontalScrollBar().maximum()==0
    d.grab().save('manager.png')
    search.setText('godotengine')
    assert items.count()==1
    d.findChild(QPushButton,'Copy link').click()
    assert QApplication.clipboard().text().startswith('https://docs.godotengine')
    search.setText('no matches')
    assert not d.findChild(QPushButton,'Open').isEnabled()
    search.setText('godot')
    d.findChild(QPushButton,'New tab').click()
QTimer.singleShot(140,manager)
w.bookmarks()
assert w.tabs.count()==2
assert w.view().page().requestedUrl().host()=='docs.godotengine.org'
assert w.saved()==marks
w.toggle_shelf()
assert not w.shelf.isVisible()
QTimer.singleShot(50,w.close)
app.exec()
print('Bookmark UI passed')
