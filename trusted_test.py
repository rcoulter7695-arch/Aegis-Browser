from aegis import *
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QCoreApplication,QEvent
from types import SimpleNamespace
import tempfile,aegis
tmp=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a:QSettings(tmp.name+'/test.ini',QSettings.Format.IniFormat)
app=QApplication(['AevoraFixture'])
aegis.QSettings().setValue('startup',False)
w=Window()
assert w.profile.isOffTheRecord()
sites=frozenset(['claude.ai','www.claude.ai','accounts.google.com'])
def permit(origin,rule=0,deny=()):
 return trust_policy(sites,rule,deny)(SimpleNamespace(firstPartyUrl=QUrl('https://claude.ai'),origin=QUrl(origin)))
assert permit('https://accounts.google.com')
for bad in ['http://claude.ai','https://evil@claude.ai','https://claude.ai:444','https://claude.ai.invalid']:
 assert not permit(bad)
assert not permit('https://claude.ai',2)
assert not permit('https://claude.ai',0,sites)
w.guard.ai=True
v=w.view()
v.url=lambda:QUrl('https://claude.ai/login')
QMessageBox.question=lambda *a:QMessageBox.StandardButton.Yes
from PyQt6.QtWebEngineWidgets import QWebEngineView
orig=QWebEngineView.setUrl
QWebEngineView.setUrl=lambda *a:None
w.open_trusted()
saved=w.view().page().profile()
assert not saved.isOffTheRecord() and saved is not w.profile and saved.trusted==sites
assert saved.scripts().toList()
assert not w.view().page().acceptNavigationRequest(QUrl('https://other.test'),Page.NavigationType.NavigationTypeTyped,True)
w.apply_settings()
assert w.profile.isOffTheRecord()
w.close()
QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
print("Trusted profile separation, script registration, origin and denial tests passed")
