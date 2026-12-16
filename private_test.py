from aegis import *
from PyQt6.QtCore import QDateTime,QTimer
from PyQt6.QtNetwork import QNetworkCookie
from PyQt6.QtTest import QTest
app=QApplication(['Aegis'])
QSettings('Aegis','Browser').setValue('startup',False)
w=Window()
assert w.profile.isOffTheRecord()
w.show()
QTest.qWait(600)
assert not any(c[-1]==b'aegistest' for c in w.cookies)
if os.getenv('SET_TEST_COOKIE'):
    c=QNetworkCookie(b'aegistest',b'private-fixture')
    c.setExpirationDate(QDateTime.currentDateTime().addDays(10))
    c.setPath('/')
    w.jar.setCookie(c,QUrl('https://session.invalid/'))
    QTest.qWait(600)
    assert any(c[-1]==b'aegistest' for c in w.cookies)
    print('Persistent test cookie accepted')
else:print('No test cookie after restart')
w.close()
QTimer.singleShot(150,app.quit)
app.exec()
