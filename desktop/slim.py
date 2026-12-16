from PyQt6.QtCore import Qt,QSize,QSignalBlocker
from PyQt6.QtWidgets import QStackedWidget,QTabBar,QWidget,QHBoxLayout,QPushButton
from PyQt6.QtGui import QIcon,QPainter,QPixmap,QShortcut,QKeySequence
from PyQt6.QtSvg import QSvgRenderer

paths={
'←':'M15 4l-8 8 8 8','→':'M9 4l8 8-8 8',
'↻':'M21 4v6h-6 M20 10a8.5 8.5 0 1 0 0 5',
'Home':'M3 11l9-8 9 8 M5 10v10h5v-6h4v6h5V10',
'＋':'M5 12h14 M12 5v14',
'☆':'M12 2l3 6.5 7 1-5 5 1.2 7-6.2-3.3-6.2 3.3 1.2-7-5-5 7-1Z',
'Bookmarks':'M6 4q0-1 1-1h10q1 0 1 1v17l-6-4-6 4Z',
'Video':'M4 4h16q2 0 2 2v12q0 2-2 2H4q-2 0-2-2V6q0-2 2-2Z M10 8l6 4-6 4Z',
'Downloads':'M12 3v12 M7 10l5 5 5-5 M4 16v4h16v-4',
'Settings':'M3 6h18 M3 12h18 M3 18h18',
'Tabs':'M6 9l6 6 6-6'}
def render(label,light):
    color='#183342' if light else '#dce9f1'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{paths[label]}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    pm=QPixmap(60,60)
    pm.fill(Qt.GlobalColor.transparent)
    painter=QPainter(pm)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    return QIcon(pm)

def icons(window,light):
    for button in [window.tabs.plus,window.tab_picker]+window.bar.findChildren(QPushButton):
        label=button.property('command') or button.text()
        if label not in paths:continue
        if not button.property('command'):
            button.setProperty('command',label)
            name={'←':'Back','→':'Forward','↻':'Reload','＋':'New tab • Ctrl+T','☆':'Save bookmark'}.get(label,label)
            button.setAccessibleName(name)
            button.setToolTip(button.toolTip() or name)
            button.setText('')
            button.setStyleSheet('QPushButton{padding:0;border:none;background:transparent;border-radius:5px} QPushButton:hover,QPushButton:pressed{background:rgba(117,166,186,70)} QPushButton:focus{border:1px solid #41b5a5} QPushButton::menu-indicator{width:0;height:0}')
            button.setFixedSize(30,29)
            button.setIconSize(QSize(19,19))
        button.setIcon(render(label,light))

class Pages(QStackedWidget):
    def __init__(self,w):
        super().__init__(w)
        self.row=QWidget(w)
        self.row.setObjectName('tabStrip')
        layout=QHBoxLayout(self.row)
        layout.setContentsMargins(4,2,4,0)
        layout.setSpacing(3)
        t=self.strip=QTabBar(self.row)
        t.setExpanding(False)
        t.setDocumentMode(True)
        t.setElideMode(Qt.TextElideMode.ElideRight)
        t.setDrawBase(False)
        t.setUsesScrollButtons(True)
        layout.addWidget(t)
        self.plus=QPushButton('＋')
        self.plus.clicked.connect(lambda:w.new())
        QShortcut(QKeySequence('Ctrl+T'),w).activated.connect(lambda:w.new())
        layout.addWidget(self.plus)
        layout.addStretch(1)
        w.setMenuWidget(self.row)
        self.tabCloseRequested=t.tabCloseRequested
        self.setTabsClosable=t.setTabsClosable
        self.setMovable=t.setMovable
        self.setTabText=t.setTabText
        self.setTabIcon=t.setTabIcon
        t.currentChanged.connect(self.setCurrentIndex)
        self.currentChanged.connect(t.setCurrentIndex)
        t.tabMoved.connect(self.reorder)
        for seq,step in [('Ctrl+Tab',1),('Ctrl+Shift+Tab',-1)]:
            QShortcut(QKeySequence(seq),w).activated.connect(lambda delta=step:self.setCurrentIndex((self.currentIndex()+delta)%max(1,self.count())))
    def tabBar(self):return self.strip
    def addTab(self,page,title):
        index=self.addWidget(page)
        self.strip.addTab(title)
        return index
    def removeTab(self,i):
        page=self.widget(i)
        with QSignalBlocker(self.strip):
            self.strip.removeTab(i)
            self.removeWidget(page)
            self.strip.setCurrentIndex(self.currentIndex())
    def reorder(self,old,new):
        current=self.currentWidget()
        page=self.widget(old)
        with QSignalBlocker(self):
            self.removeWidget(page)
            self.insertWidget(new,page)
            self.setCurrentWidget(current)
