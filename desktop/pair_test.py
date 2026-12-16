from aegis import *
import aegis,tempfile,nearby
from pairing import addresses
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
app=QApplication(['Aegis'])
td=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *args:QSettings(td.name+'/unit.ini',QSettings.Format.IniFormat)
aegis.QSettings().setValue('startup',False)
w=Window()
print(addresses(),flush=True)
w.show()
import pairing,ipaddress
if not addresses():
    nearby.NETS.append(ipaddress.ip_network("127.0.0.0/8"))
    pairing.addresses=addresses=lambda:["127.0.0.1"]
ip=addresses()[0]
code=nearby.make_code(ip)
w.prefs.setValue('localRole','host')
w.prefs.setValue('localCode',code)
w.pair_tick()
assert w.listener
def check():
    d=app.activeModalWidget()
    assert d.findChild(QLineEdit).text()==code
    assert any(l.pixmap() and not l.pixmap().isNull() for l in d.findChildren(QLabel))
    d.reject()
QTimer.singleShot(50,check)
w.pair_dialog()
import threading
out=[]
def client():
    data={'link:https://mobile.example':'Test'}
    out.append(nearby.exchange(code,data,None))
t=threading.Thread(target=client);t.start()
for i in range(150):
    if not t.is_alive():break
    QTest.qWait(50)
assert out and w.saved()['https://mobile.example']=='Test'
print('Pairing dialog and host passed')
QTimer.singleShot(10,w.close)
app.exec()
