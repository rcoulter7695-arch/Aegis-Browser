# Copyright 2026 Randall Coulter • GPL-3.0
from PyQt6.QtCore import Qt,QUrl
from PyQt6.QtGui import QKeySequence,QShortcut
from PyQt6.QtWidgets import (QToolBar,QLabel,QLineEdit,QPushButton,QCheckBox,
    QDialog,QListWidget,QListWidgetItem,QVBoxLayout,QHBoxLayout,QMessageBox)
from PyQt6.QtWebEngineCore import QWebEnginePage
from features import hosts

def button(container,text,fn):
    b=QPushButton(text)
    b.setAutoDefault(False)
    b.clicked.connect(lambda _:fn())
    container.addWidget(b)
    return b

class Navigation:
    def navigation_init(self):
        self.findbar=QToolBar('Find on page',self)
        self.findbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.BottomToolBarArea,self.findbar)
        self.term=QLineEdit()
        self.term.setPlaceholderText('Find on this page')
        self.term.setClearButtonEnabled(True)
        self.findbar.addWidget(self.term)
        self.matches=QLabel()
        self.findbar.addWidget(self.matches)
        self.case=QCheckBox('Match case')
        self.findbar.addWidget(self.case)
        button(self.findbar,'Previous',lambda:self.locate(True))
        button(self.findbar,'Next',self.locate)
        button(self.findbar,'Close',self.end_find)
        self.term.textChanged.connect(lambda _:self.locate())
        self.term.returnPressed.connect(self.locate)
        self.case.toggled.connect(lambda _:self.locate())
        self.findbar.hide()
        for key,fn in [('Ctrl+F',self.begin_find),('F3',self.locate),('Shift+F3',lambda:self.locate(True)),('Ctrl+Shift+A',self.tab_search)]:
            QShortcut(QKeySequence(key),self).activated.connect(fn)
        self.tabs.currentChanged.connect(lambda _:self.end_find(False))
        self.tab_picker=button(self.bar,'Tabs',self.tab_search)
        self.tab_picker.setToolTip('Search open tabs • Ctrl+Shift+A')
    def begin_find(self):
        if getattr(self,'video_view',None):self.escape()
        self.findbar.show()
        self.term.setFocus()
        self.term.selectAll()
    def end_find(self,focus=True):
        if self.findbar.isHidden():return
        self.findbar.hide()
        self.term.blockSignals(True)
        self.term.clear()
        self.term.blockSignals(False)
        self.matches.clear()
        for n in range(self.tabs.count()):self.tabs.widget(n).page().findText('')
        if focus and self.view():self.view().setFocus()
    def locate(self,back=False):
        if self.findbar.isHidden():self.begin_find();return
        v=self.view()
        if not v:return
        flags=QWebEnginePage.FindFlag(0)
        if back:flags |= QWebEnginePage.FindFlag.FindBackward
        if self.case.isChecked():flags |= QWebEnginePage.FindFlag.FindCaseSensitively
        v.page().findText(self.term.text(),flags)
    def search_result(self,v,result):
        if self.findbar.isHidden() or self.view()!=v:return
        self.matches.setText(f' {result.activeMatch()} of {result.numberOfMatches()} ' if self.term.text() else '')
    def tab_search(self):
        d=QDialog(self);d.setWindowTitle('Search tabs');d.resize(530,380)
        layout=QVBoxLayout(d)
        query=QLineEdit();query.setPlaceholderText('Search titles and domains')
        rows=QListWidget()
        layout.addWidget(query);layout.addWidget(rows)
        views=[]
        for i in range(self.tabs.count()):
            v=self.tabs.widget(i)
            views.append(v)
            item=QListWidgetItem(v.icon(),(v.title() or 'New tab')+'   •   '+v.url().host())
            rows.addItem(item)
        def filter_rows(text):
            first=-1
            for i in range(rows.count()):
                item=rows.item(i)
                hide=not all(w in item.text().casefold() for w in text.casefold().split())
                item.setHidden(hide)
                if not hide and first<0:first=i
            rows.setCurrentRow(first)
        def choose():
            i=rows.currentRow()
            if i>=0 and not rows.item(i).isHidden():
                from PyQt6 import sip
                if not sip.isdeleted(views[i]) and self.tabs.indexOf(views[i])>=0:self.tabs.setCurrentWidget(views[i])
                d.accept()
        query.textChanged.connect(filter_rows)
        query.returnPressed.connect(choose)
        rows.itemActivated.connect(lambda _:choose())
        button(layout,'Switch to tab',choose)
        rows.setCurrentRow(self.tabs.currentIndex())
        query.setFocus()
        d.exec()
        d.deleteLater()
    def exceptions_dialog(self):
        d=QDialog(self);d.setWindowTitle('Saved Shield rules');d.resize(560,395)
        layout=QVBoxLayout(d)
        label=QLabel('Removing a host restores its default Shield rules. Reload open pages afterwards.')
        label.setWordWrap(True);layout.addWidget(label)
        rows=QListWidget();layout.addWidget(rows)
        keys={'unshield':'filters paused','allowCookies':'third-party cookies allowed','denyCookies':'cookies blocked'}
        def refresh():
            rows.clear()
            allsites={}
            for key,desc in keys.items():
                for host in hosts(self.prefs,key):allsites.setdefault(host,[]).append(desc)
            for host in sorted(allsites):
                item=QListWidgetItem(host+'   •   '+', '.join(allsites[host]))
                item.setData(Qt.ItemDataRole.UserRole,host)
                rows.addItem(item)
            rows.setCurrentRow(0)
            selected.setEnabled(bool(allsites));clear.setEnabled(bool(allsites))
            if not allsites:rows.addItem('No saved Shield exceptions')
        def discard(every):
            if not rows.currentItem():return
            target=rows.currentItem().data(Qt.ItemDataRole.UserRole)
            if not target:return
            if every and QMessageBox.question(d,'Reset Shield','Remove all saved Shield rules?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
            for key in keys:
                values=hosts(self.prefs,key)-{target}
                self.prefs.setValue(key,'' if every else ','.join(sorted(values)))
            self.prefs.sync()
            self.apply_settings()
            refresh()
        row=QHBoxLayout();layout.addLayout(row)
        selected=button(row,'Remove selected',lambda:discard(False))
        clear=button(row,'Reset all',lambda:discard(True))
        button(row,'Close',d.accept)
        refresh()
        d.exec()
        d.deleteLater()
