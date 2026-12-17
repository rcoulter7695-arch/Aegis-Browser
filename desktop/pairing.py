# Copyright © 2026 Randall Coulter — GPL-3.0
import io,json,threading,datetime
from PyQt6.QtCore import QTimer,Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtNetwork import QNetworkInterface
from PyQt6.QtWidgets import (QApplication,QDialog,QLineEdit,QLabel,QVBoxLayout,QPushButton,
                             QComboBox,QMessageBox)
import segno,nearby,vault

def addresses():
    return list(dict.fromkeys(a.toString() for a in QNetworkInterface.allAddresses() if nearby.private(a.toString())))
def clock():return datetime.datetime.now().strftime('%H:%M:%S')

class Pairing:
    def pair_init(self):
        self.listener=None
        self.pair_busy=False
        self.pair_status='Not connected'
        self.pair_generation=0
        self.pair_event.connect(self.pair_process)
        self.local_timer=QTimer(self)
        self.local_timer.timeout.connect(self.pair_tick)
        self.local_timer.start(30000)
        QTimer.singleShot(200,self.pair_tick)
    def pair_stop(self):
        self.pair_generation+=1
        if self.listener:self.listener.close()
        self.listener=None
        self.pair_busy=False
    def pair_tick(self):
        if self.session or self.sync_busy or self.pair_busy:return
        role=self.prefs.value('localRole','')
        code=self.prefs.value('localCode','')
        if not role:return
        try:
            ip,key=nearby.parse(code)
            if role=='host':
                if not self.listener:
                    if ip not in addresses():raise OSError()
                    self.listener=nearby.Host(code,self.pair_incoming)
                    self.pair_status='Ready on '+ip
                return
            if QApplication.activeModalWidget():return
            data=self.snapshot()
            saved=self.prefs.value('localBase','')
            base=vault.decrypt(key,saved) if saved else None
        except Exception:
            self.pair_status='Unavailable. Check your network and pairing address.'
            return
        self.pair_busy=True
        generation=self.pair_generation
        def run():
            try:result=nearby.exchange(code,data,base)
            except Exception:result=None
            try:self.pair_event.emit(('client',generation,result,data))
            except RuntimeError:pass
        threading.Thread(target=run,daemon=True).start()
    def pair_incoming(self,listener,local,base):
        event=threading.Event()
        output=[]
        self.pair_event.emit(('host',listener,local,base,event,output))
        if event.wait(6) and output:return output[0]
    def pair_process(self,msg):
        if msg[0]=='host':
            _,listener,local,base,event,output=msg
            try:
                if self.listener is not listener:return
                active=QApplication.activeModalWidget()
                if active and active.objectName()!='localSync':return
                before=self.snapshot()
                result=vault.combine(local,base,before)
                if result!=before:self.pair_apply(result)
                output.append(self.snapshot())
            finally:event.set()
        else:
            _,gen,result,data=msg
            if gen!=self.pair_generation:return
            self.pair_busy=False
            if result is None:
                self.pair_status='Waiting for desktop. Check Wi-Fi and code.'
                self.statusBar().showMessage(self.pair_status,4000)
                return
            key=nearby.parse(self.prefs.value('localCode'))[1]
            combined=vault.combine(self.snapshot(),data,result)
            if combined!=self.snapshot():self.pair_apply(combined)
            self.prefs.setValue('localBase',vault.encrypt(key,result))
            self.prefs.sync()
        self.pair_status='Synced at '+clock()
        self.statusBar().showMessage(self.pair_status,3000)
    def pair_apply(self,values):
        from bookmark_ui import safe
        marks={k[5:]:v for k,v in values.items() if k.startswith('link:') and safe(k[5:])}
        self.prefs.setValue('marks',json.dumps(marks))
        for k,v in values.items():
            if k=='home' and safe(v):self.prefs.setValue(k,v)
            elif k=='zoom':self.prefs.setValue(k,int(v))
            elif k in ('startup','newtab','ads','js','images'):self.prefs.setValue(k,v=='true')
        self.prefs.sync()
        self.apply_settings()
        self.refresh_shelf()
    def pair_dialog(self):
        if self.session or self.sync_busy:
            QMessageBox.information(self,'Local sync','Sign out of server sync before pairing.')
            return
        d=QDialog(self);d.setObjectName('localSync');d.setWindowTitle('Aevora • Local sync')
        layout=QVBoxLayout(d);layout.setContentsMargins(20,18,20,18);layout.setSpacing(10)
        def button(label,fn):
            b=QPushButton(label);b.clicked.connect(fn);layout.addWidget(b)
        def text(s):
            l=QLabel(s);l.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(l);return l
        role=self.prefs.value('localRole','')
        code=self.prefs.value('localCode','')
        status=text(self.pair_status)
        timer=QTimer(d);timer.timeout.connect(lambda:status.setText(self.pair_status));timer.start(750)
        def set_role(new,c):
            self.pair_stop()
            self.prefs.setValue('localRole',new)
            self.prefs.setValue('localCode',c)
            if not c or c.split(':')[-1]!=code.split(':')[-1]:self.prefs.remove('localBase')
            self.prefs.sync()
            self.pair_status='Connecting…' if new else 'Not connected'
            d.accept()
            QTimer.singleShot(0,self.pair_tick)
            if new=='host':QTimer.singleShot(150,self.pair_dialog)
        if role=='host':
            text('Scan in Aevora on Android using Menu → Local sync.\nKeep this code private. Anyone with it can edit your data.')
            qr=segno.make(code,micro=False,error='m')
            stream=io.BytesIO();qr.save(stream,kind='png',scale=5,border=4)
            pix=QPixmap();pix.loadFromData(stream.getvalue())
            label=QLabel();label.setPixmap(pix);layout.addWidget(label,0,Qt.AlignmentFlag.AlignCenter)
            value=QLineEdit(code);value.setReadOnly(True);layout.addWidget(value)
            text('Save the code privately to rejoin. It is not a backup.')
            if not self.listener:
                choices=QComboBox();choices.addItems(addresses());layout.addWidget(choices)
                def change():
                    if choices.currentText():set_role('host',nearby.make_code(choices.currentText(),nearby.parse(code)[1]))
                button('Update host address and show new code',change)
        elif role=='join':
            text('Desktop at '+code.split(':')[1]+' • checks every 30 seconds')
            button('Sync now',lambda:(d.accept(),QTimer.singleShot(0,self.pair_tick)))
        else:
            text('Start on your main computer. Choose its home network address.\nKeep Aevora open on both devices. No cloud account required.')
            choices=QComboBox();choices.addItems(addresses());layout.addWidget(choices)
            def create():
                if choices.currentText():set_role('host',nearby.make_code(choices.currentText()))
                else:QMessageBox.information(d,'Network','Connect to a private IPv4 home network first.')
            button('Create sync group',create)
            text('Or paste the private code from another desktop.\nThis merges bookmarks and settings and remembers the key locally.')
            entry=QLineEdit();entry.setPlaceholderText('AEGIS1:…');entry.setEchoMode(QLineEdit.EchoMode.Password);layout.addWidget(entry)
            def join():
                c=entry.text().strip()
                try:ip,_=nearby.parse(c)
                except ValueError:QMessageBox.warning(d,'Pairing','Check the full pairing code.');return
                if ip in addresses():QMessageBox.warning(d,'Pairing','Join from another device.');return
                set_role('join',c)
            button('Join sync group',join)
        if role:
            def leave():
                if QMessageBox.question(d,'Local sync','Stop pairing and forget the key? Local bookmarks and settings will remain.')==QMessageBox.StandardButton.Yes:set_role('','')
            button('Stop group' if role=='host' else 'Leave group',leave)
        button('Close',d.reject)
        d.exec()
