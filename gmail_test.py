from aegis import *
from PyQt6.QtTest import QTest
from PyQt6.QtCore import QPoint
import tempfile
import aegis
folder=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *a:QSettings(folder.name+'/prefs.ini',QSettings.Format.IniFormat)
app=QApplication(['Aegis'])
aegis.QSettings().setValue('startup',False)
w=Window()
w.resize(1000,700)
w.show()
v=w.new(False)
base=Page.acceptNavigationRequest
Page.acceptNavigationRequest=lambda p,u,k,m:True if p is v.page() and u.scheme()=='data' else base(p,u,k,m)
def js(view,script):
    out=[]
    view.page().runJavaScript(script,out.append)
    for i in range(100):
        if out:return out[0]
        QTest.qWait(10)
    raise AssertionError('JavaScript timed out')
host='https://mail.google.com/mail/u/0/'
v.setHtml('<div>A B C</div><iframe></iframe>',QUrl(host+'#inbox'))
QTest.qWait(600)
draw="""(()=>{
  const rows='Item,Amount\\nSample,25'.split('\\n');
  const doc=document.querySelector('iframe').contentDocument;
  const c=doc.createElement('canvas');doc.body.appendChild(c);
  const ctx=c.getContext('2d');ctx.font='16px sans-serif';
  for(let i=0;i<rows.length;i++){
    rows[i].split(',').forEach((val,j)=>ctx.fillText(val,10+j*125,20+i*30));
  }
  try{return ctx.getImageData(5,30,250,30).data.some(x=>x>0)?'cells visible':'empty'}
  catch(e){return e.name}
})()"""
def route(fragment):
    js(v,'location.hash='+repr(fragment))
    QTest.qWait(250)
    result=js(v,draw)
    print(fragment,result,flush=True)
    return result
assert js(v,draw)=='SecurityError'
assert route('inbox?projector=1')=='cells visible'
assert not w.tabs.widget(0).settings().testAttribute(QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled)
assert route('inbox')=='SecurityError'
js(v,"history.pushState({},'', '#inbox?projector=1')")
QTest.qWait(250)
assert js(v,draw)=='cells visible'
js(v,"history.replaceState({},'', '#inbox')")
QTest.qWait(250)
assert js(v,draw)=='SecurityError'
assert route('sent/abcd?part=1&projector=1')=='cells visible'
assert route('inbox?projector=0')=='SecurityError'
assert route('inbox?notprojector=1')=='SecurityError'
attr=QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled
for origin in ['http://mail.google.com','https://mail.google.com.other.invalid','https://mail.google.com:8443','https://other.invalid','https://accounts.google.com']:
    w.site_settings(v,QUrl(origin+'/mail/u/0/#inbox?projector=1'))
    assert not v.settings().testAttribute(attr)
assert not w.profile.settings().testAttribute(attr)
w.close()
print('Gmail preview and isolation passed')
