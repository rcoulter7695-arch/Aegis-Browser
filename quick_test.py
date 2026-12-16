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
from unittest.mock import patch
from PyQt6.QtWidgets import QLineEdit,QListWidget,QInputDialog,QMessageBox
marks={'https://example.org/'+str(i):'Bookmark '+str(i) for i in range(35)}
w.store_marks(marks)
w.fill_menu()
assert sum(a.toolTip().startswith('https://') for a in w.bmenu.actions())==7
w.toggle_shelf()
def click(text):
    next(b for b in app.activeModalWidget().findChildren(QPushButton) if b.text()==text).click()
def edit():
    d=app.activeModalWidget()
    items=d.findChild(QListWidget,'shortcuts')
    assert items.count()==20
    search=d.findChild(QLineEdit)
    search.setText('Bookmark 11')
    click('Add to Quick access')
    assert items.count()==21
    with patch.object(QInputDialog,'getText',return_value=('Work schedule',True)):
        click('Rename')
    click('Down')
    assert items.item(1).text()=='Work schedule'
    search.clear()
    click('Save')
QTimer.singleShot(100,edit)
w.edit_quick()
w.fill_menu()
assert any(a.text()=='More shortcuts' for a in w.bmenu.actions())
assert list(w.quick_items().values())[1]=='Work schedule'
assert len(w.quick_items())==21 and w.saved()==marks
assert len(w.shelf.actions())==23
def remove():
    click('Remove')
    click('Save')
QTimer.singleShot(80,remove)
w.edit_quick()
assert len(w.quick_items())==20 and w.saved()==marks
with patch.object(w,'view') as view:
    view.return_value.url.return_value=QUrl('https://example.org/2')
    w.quick_current()
assert next(iter(w.quick_items()))=='https://example.org/2'
w.prefs.sync()
assert len(w.quick_items())==21
def reset():
    with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.Yes):
        click('Restore recent bookmarks')
QTimer.singleShot(80,reset)
w.edit_quick()
assert not w.prefs.contains('quickAccessV1') and w.saved()==marks
w.close()
print('Quick access add, rename, reorder, overflow, remove, current tab and reset passed')
