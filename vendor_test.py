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
host='https://vendorsuite.drhorton.com'
def js(view,script):
    out=[]
    view.page().runJavaScript(script,out.append)
    for i in range(100):
        if out:return out[0]
        QTest.qWait(10)
    raise AssertionError('JavaScript timed out')
html="""<canvas width=250 height=100></canvas>
<button style="position:fixed;inset:0" onclick="let doc=window.open('about:blank','order');if(doc)doc.document.write('<title>Sample order</title>')">Preview</button>
<script>
const ctx=document.querySelector('canvas').getContext('2d');
ctx.strokeRect(0,0,240,90);
ctx.fillStyle='#224466';ctx.fillRect(5,5,20,20);
try {
 if(ctx.getImageData(10,10,1,1).data[0]===34){
  ctx.fillText("Sample order",35,25);document.title='rendered'
 }else document.title='pixel mismatch'
}catch(e){document.title=e.name}
</script>"""
# setHtml uses a data URL. Run the HTTPS navigation callback first, as a real link would.
kind=Page.NavigationType.NavigationTypeLinkClicked
assert base(v.page(),QUrl(host+"/"),kind,True)
QTest.qWait(40)
v.setHtml(html,QUrl(host+'/#purchaseorders'))
QTest.qWait(850)
print('Preview',js(v,'document.title'),flush=True)
print('Readback',js(v,"(()=>{try{return ctx.getImageData(10,10,1,1).data[0]}catch(e){return e.name}})()"),flush=True)
assert js(v,'document.title')=='rendered'
js(v,'''
let f=document.createElement('iframe');
document.body.appendChild(f);
let canvas=f.contentDocument.createElement('canvas');
f.contentDocument.body.appendChild(canvas);
let c=canvas.getContext('2d');
c.font='18px sans-serif';
c.fillText('Example order',10,32);
document.title=c.getImageData(0,0,250,60).data.some(x=>x>0)?'text ready':'blank';
''')
assert js(v,'document.title')=='text ready'
n=w.tabs.count()
QTest.mouseClick(v.focusProxy(),Qt.MouseButton.LeftButton,pos=QPoint(50,50))
QTest.qWait(500)
print('Tabs',n,w.tabs.count(),'title',js(w.view(),'document.title'),flush=True)
assert w.tabs.count()==n+1
assert js(w.view(),'document.title')=='Sample order'
attr=QWebEngineSettings.WebAttribute.ReadingFromCanvasEnabled
assert w.view().settings().testAttribute(attr)
assert not w.profile.settings().testAttribute(attr)
child=w.view()
assert base(child.page(),QUrl('blob:'+host+'/123'),kind,True)
assert not base(child.page(),QUrl('blob:https://other.invalid/123'),kind,True)
for url in ['https://vendorsuite.drhorton.com.example.org','https://vendorsuite.drhorton.com:8443','https://other.invalid']:
    u=QUrl(url)
    assert not vendor_site(u)
    assert base(child.page(),u,kind,True)
    assert not child.settings().testAttribute(attr)
    w.site_settings(child,u)
    assert not child.settings().testAttribute(attr)
assert not vendor_site(QUrl('http://vendorsuite.drhorton.com'))
assert not vendor_site(QUrl('https://test@vendorsuite.drhorton.com'))
assert not base(child.page(),QUrl('about:blank'),kind,True)
assert not base(child.page(),QUrl('file:///sample.pdf'),kind,True)
w.close()
print('Viewer, popup and site isolation passed')
