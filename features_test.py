from PyQt6.QtCore import QTimer
from aegis import *
from PyQt6.QtTest import QTest
from types import SimpleNamespace
import tempfile,aegis
folder=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a:QSettings(folder.name+'/prefs.ini',QSettings.Format.IniFormat)
app=QApplication(['Aegis'])
aegis.QSettings().setValue('startup',False)
w=Window()
w.show()
assert clean(QUrl('https://example.org/p?q=a%26b&utm_source=z&fbclid=x#top')).toEncoded().data()==b'https://example.org/p?q=a%26b#top'
for tail in ['?code=one&utm_medium=z','?signature=x&gclid=x']:
    url=QUrl('https://example.org/'+tail)
    assert clean(url)==url
w.prefs.setValue('unshield','example.org')
w.prefs.setValue('allowCookies','example.org')
w.prefs.setValue('theme','Light')
w.apply_settings()
src=QUrl('https://example.org/')
ad=QUrl('https://www.google-analytics.com/analytics.js')
assert not w.guard.denies(ad,src,'script')
assert w.guard.denies(ad,QUrl('https://example.org.invalid/'),'script')
assert w.guard.denies(QUrl('http://example.org'),src,'script')
req=SimpleNamespace(firstPartyUrl=src,origin=ad,thirdParty=True)
assert w.cookie_policy(req)
w.prefs.setValue('rule',2)
w.apply_settings()
assert not w.cookie_policy(req)
w.closed.append(src)
w.reopen()
assert w.tabs.count()==2 and not w.closed
w.freeze_tabs()
w.remove(1)
w.record('example.org','tracker.invalid')
def verify():
    dialog=app.activeModalWidget()
    assert dialog.findChild(QListWidget).count()==1
    dialog.reject()
QTimer.singleShot(100,verify)
w.shield_dialog()
w.close()
QTest.qWait(300)
print('Shield, site isolation, block-all, URL cleaning, theme and tab checks passed')
