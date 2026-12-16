from aegis import AddressBar,QApplication,QLineEdit,Qt
from PyQt6.QtWidgets import QWidget,QVBoxLayout
from PyQt6.QtCore import QPoint
from PyQt6.QtTest import QTest
app=QApplication([])
w=QWidget()
layout=QVBoxLayout(w)
other=QLineEdit()
bar=AddressBar()
layout.addWidget(other)
layout.addWidget(bar)
url='https://example.org/path?search=testing'
bar.setText(url)
w.resize(560,120)
w.show()
w.activateWindow()
QTest.qWait(100)
left=Qt.MouseButton.LeftButton
pos=QPoint(35,bar.height()//2)
other.setFocus()
QTest.mouseClick(bar,left,pos=pos)
assert bar.selectedText()==url,bar.selectedText()
QTest.mouseClick(bar,left,pos=pos)
assert not bar.hasSelectedText()
other.setFocus()
end=QPoint(120,pos.y())
QTest.mousePress(bar,left,pos=pos)
QTest.mouseMove(bar,end,30)
QTest.mouseRelease(bar,left,pos=end)
assert 0<len(bar.selectedText())<len(url),bar.selectedText()
other.setFocus()
QTest.mouseClick(bar,left,pos=pos)
QTest.keyClicks(bar,'new search')
assert bar.text()=='new search'
print('Address tests passed')
