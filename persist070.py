import sys,os
sys.path.insert(0,os.path.abspath('AppDir/usr/app'))
from aegis import *
from PyQt6.QtNetwork import QNetworkCookie
from PyQt6.QtCore import QTimer,QDateTime
app=QApplication(['Aegis'])
prefs=QSettings('Aegis','Browser')
for k,v in [('startup',False),('privacy','Standard'),('remember',True),('ytlogin',True)]:prefs.setValue(k,v)
prefs.sync()
w=Window()
print(w.profile.persistentStoragePath(),w.profile.persistentCookiesPolicy(),flush=True)
assert not w.profile.isOffTheRecord() and hasattr(w,'video_script')
c=QNetworkCookie(b'fixture',b'test')
c.setExpirationDate(QDateTime.currentDateTimeUtc().addDays(1))
c.setPath('/')
c.setSecure(True)
if sys.argv[1]=='write':w.jar.setCookie(c,QUrl('https://session.invalid/'))
QTimer.singleShot(500,w.jar.loadAllCookies)
values=[]
w.show()
if sys.argv[1]=="read":
    Page.acceptNavigationRequest=lambda self,u,k,m:u.scheme()=="data"
    w.jar.setCookieFilter(lambda req:req.firstPartyUrl.scheme()=="data" and req.origin.host()=="session.invalid" or w.cookie_policy(req))
    w.view().loadFinished.connect(lambda ok:w.view().page().runJavaScript("document.cookie",lambda val:values.append(val)))
    w.view().setHtml("<p>test</p>",QUrl("https://session.invalid/"))
QTimer.singleShot(1500,w.close)
app.exec()
if sys.argv[1]=="write":assert any(name==b"fixture" for domain,path,name in w.cookies)
else:assert values==["fixture=test"],values
print(sys.argv[1],'passed')
