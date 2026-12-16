import time,resource
start=time.perf_counter()
from aegis import *
from PyQt6.QtCore import QTimer
app=QApplication(['AegisBench'])
s=QSettings('Aegis','Browser')
s.setValue('startup',False)
w=Window()
w.show()
print('window_ms',round(1000*(time.perf_counter()-start)),flush=True)
def run():
    t=time.perf_counter()
    def loaded(ok):
        if not ok:app.exit(2);return
        print('local_ms',round(1000*(time.perf_counter()-t)),'peak_parent_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
        app.exit(0)
    global page
    page=QWebEnginePage(w.profile,w)
    page.loadFinished.connect(loaded)
    page.setHtml('<h1>Aegis</h1>'+'<p>Local benchmark</p>'*500)
QTimer.singleShot(750,run)
QTimer.singleShot(15000,lambda:app.exit(3))
sys.exit(app.exec())
