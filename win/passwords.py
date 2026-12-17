# Copyright © 2026 Randall Coulter — GPL-3.0
import os,json,hashlib,secrets,string
from pathlib import Path
from Cryptodome.Cipher import AES
from PyQt6.QtCore import QStandardPaths,QSaveFile,QIODevice,QTimer,Qt,QLockFile
from PyQt6.QtWidgets import (QApplication,QDialog,QFormLayout,QLineEdit,QPushButton,
    QLabel,QListWidget,QMessageBox,QHBoxLayout)

def origin(url):
    if url.scheme()!='https' or not url.host() or url.userInfo():return ''
    host=url.toAce(url.host()).data().decode('ascii').lower()
    if not host:return ''
    return 'https://'+host+(':'+str(url.port()) if url.port(443)!=443 else '')

def derive(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600000,32)

def seal(key,salt,items):
    nonce=os.urandom(12)
    aes=AES.new(key,AES.MODE_GCM,nonce=nonce)
    body,tag=aes.encrypt_and_digest(json.dumps(items).encode())
    return salt+nonce+tag+body

def unlock(password,data):
    if len(data)<46:raise ValueError()
    key=derive(password,data[:16])
    return decode_key(key,data)

def decode_key(key,data):
    if len(data)<46 or len(key)!=32:raise ValueError()
    aes=AES.new(key,AES.MODE_GCM,nonce=data[16:28])
    return key,json.loads(aes.decrypt_and_verify(data[44:],data[28:44]))

def import_rows(path,existing):
    import csv,io
    from PyQt6.QtCore import QUrl
    with open(path,'rb') as stream:raw=stream.read(8000001)
    if len(raw)>8000000:raise ValueError()
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    headers=[h.strip().lower() for h in next(reader,[])]
    indexes=[headers.index(h) for h in ('url','username','password')]
    seen={(s,u) for s,u,_ in existing}
    added=[]
    skipped=0
    for row in reader:
        if not row:continue
        if len(row)!=len(headers):
            skipped+=1;continue
        url,user,secret=[row[i] for i in indexes]
        host=origin(QUrl(url,QUrl.ParsingMode.StrictMode))
        if not host or not user.strip() or not secret or (host,user) in seen or any(x in user for x in '\r\n\x00'):
            skipped+=1;continue
        seen.add((host,user))
        added.append([host,user,secret])
    return added,skipped

def remembered_fill(parent,view,site,key,data):
    from PyQt6.QtWidgets import QInputDialog
    _,entries=decode_key(key,data)
    matches=[row for row in entries if row[0]==site]
    if not matches:
        parent.statusBar().showMessage('No saved login for this site. Use Save login first.',5000)
        return
    index=0
    if len(matches)>1:
        names=[str(i+1)+' • '+row[1] for i,row in enumerate(matches)]
        name,ok=QInputDialog.getItem(parent,'Choose a login',site,names,0,False)
        if not ok:return
        index=names.index(name)
    if view!=parent.view() or origin(view.url())!=site:return
    script=Path(__file__).with_name('fill.js').read_text()
    args=','.join(json.dumps(v) for v in matches[index])
    view.page().runJavaScript('('+script+')('+args+')',1,
        lambda ok:parent.statusBar().showMessage('Login filled' if ok else 'No matching empty login form.',4500))

def manage(parent,quick=None):
    view=parent.view()
    path=Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))/'passwords-v1.bin'
    try:path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    except OSError:
        QMessageBox.warning(parent,'Passwords','Cannot open the local data folder.')
        return
    lock=QLockFile(str(path)+'.lock')
    if not lock.tryLock(0):
        QMessageBox.warning(parent,'Passwords','Vault busy or unavailable.')
        return
    site=origin(parent.view().url())
    import device_unlock as device
    from PyQt6.QtWidgets import QCheckBox
    device_file=path.with_name('autofill-v1.bin')
    failed=False
    if quick=='fill' and site and path.exists() and device.enabled(device_file):
        try:
            remembered_fill(parent,view,site,device.load(device_file),path.read_bytes())
        except (ValueError,OSError):
            failed=True
        else:
            lock.unlock()
            return
    d=QDialog(parent)
    d.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose,True)
    d.setWindowTitle('Aevora passwords • Local only')
    d.setMinimumWidth(420)
    f=QFormLayout(d)
    def label(text):
        l=QLabel(text)
        l.setTextFormat(Qt.TextFormat.PlainText)
        l.setWordWrap(True)
        f.addRow(l)
        return l
    label(site or 'Open an HTTPS login page to save or fill credentials.')
    new=not path.exists()
    hint=label('Create a master passphrase of at least 14 characters. No reset or recovery.' if new else 'Unlock with your master passphrase.')
    if quick:label('Unlock to fill the matching account.' if quick=='fill' else 'Unlock to review and save the login typed on this page.')
    def field(title,hidden=False):
        e=QLineEdit()
        if hidden:e.setEchoMode(QLineEdit.EchoMode.Password)
        f.addRow(title,e)
        return e
    master=field('Master passphrase',True)
    again=field('Confirm',True) if new else None
    remember=QCheckBox('Remember this device for Autofill')
    f.addRow(remember)
    warning=label('Anyone using your unlocked device can fill saved logins.')
    forget=QPushButton('Forget this device')
    f.addRow(forget)
    def toggle():
        active=device.enabled(device_file)
        forget.setVisible(active)
        remember.setVisible(not active or failed)
        if active:warning.setText('Autofill is enabled. Managing logins still requires your passphrase.')
    def revoke():
        try:device.forget(device_file)
        except OSError:
            warning.setText('Could not turn off device access.');return
        remember.setChecked(False)
        toggle()
        warning.setText('Device access removed. Your saved passwords are unchanged.')
    forget.clicked.connect(revoke)
    toggle()
    if failed:hint.setText('Device unlock unavailable. Use your passphrase.')
    go=QPushButton('Create vault' if new else 'Unlock')
    f.addRow(go)
    timer=QTimer(d)
    timer.setSingleShot(True)
    timer.timeout.connect(d.reject)
    timer.start(120000)
    state={}
    def commit(entries):
        raw=seal(state['key'],state['salt'],entries)
        out=QSaveFile(str(path))
        if not out.open(QIODevice.OpenModeFlag.WriteOnly) or out.write(raw)!=len(raw) or not out.commit():
            hint.setText('Could not write the vault. No changes saved.')
            return False
        state['items']=entries
        return True
    def enter():
        password=master.text()
        if new and (len(password)<14 or password!=again.text()):
            hint.setText('Use at least 14 characters and match both entries.')
            return
        try:
            if new:
                state['salt']=os.urandom(16)
                state['key']=derive(password,state['salt'])
                if not commit([]):return
            else:
                data=path.read_bytes()
                state['salt']=data[:16]
                state['key'],state['items']=unlock(password,data)
        except (ValueError,OSError):
            master.clear()
            hint.setText('Incorrect passphrase or unreadable vault.')
            return
        master.clear()
        if again:again.clear()
        if remember.isChecked():
            try:device.save(device_file,state['key'])
            except OSError:
                device._session[device_file]=state['key']
                QMessageBox.information(d,'Session only','System key storage is unavailable. Autofill will remember this unlock until Aevora closes. On Linux, check secret-tool and your desktop keyring.')
        for e in [go,master,again,remember,warning,forget]:
            if e:f.setRowVisible(e,False)
        hint.setText('Select an account or enter a new one. Locks after two minutes.')
        timer.start(120000)
        search=field('Find login')
        rows=QListWidget()
        def filter_rows(term):
            for i in range(rows.count()):
                row=rows.item(i)
                row.setHidden(term.casefold() not in row.text().casefold())
            if rows.currentItem() and rows.currentItem().isHidden():rows.setCurrentRow(-1)
        search.textChanged.connect(filter_rows)
        f.addRow(rows)
        user=field('Username')
        secret=field('Password',True)
        def reload():
            search.clear();rows.clear()
            for s,u,p in state['items']:rows.addItem(s+'   '+u)
        def choose(i):
            if i>=0:
                s,u,p=state['items'][i]
                user.setText(u);secret.setText(p)
                hint.setText("Selected "+s if s==site else "Different site. Open that site to update or fill.")
        rows.currentRowChanged.connect(choose)
        reload()
        def save():
            u,p=user.text().strip(),secret.text()
            if rows.currentRow()>=0 and state["items"][rows.currentRow()][0]!=site:
                hint.setText("Select New first to add a different site.");return
            if not site or not u or not p or site!=origin(parent.view().url()):
                hint.setText('Check the site, username and password.');return
            entries=[r for r in state['items'] if r[:2]!=[site,u]]
            if len(entries)!=len(state['items']) and QMessageBox.question(d,'Replace password','Replace this saved login?')!=QMessageBox.StandardButton.Yes:return
            if not state:return
            if commit(entries+[[site,u,p]]):
                reload();rows.setCurrentRow(rows.count()-1);hint.setText('Saved locally.')
        def delete():
            i=rows.currentRow()
            if i<0:return
            if QMessageBox.question(d,'Remove login','Delete the selected login?')!=QMessageBox.StandardButton.Yes or not state:return
            if commit(state['items'][:i]+state['items'][i+1:]):
                user.clear();secret.clear();reload()
        def fill():
            i=rows.currentRow()
            if i<0 or state['items'][i][0]!=site or not site or site!=origin(parent.view().url()):
                hint.setText('Select a saved login for this exact site.');return
            script=Path(__file__).with_name('fill.js').read_text()
            args=','.join(json.dumps(v) for v in state['items'][i])
            d.accept()
            parent.view().page().runJavaScript('('+script+')('+args+')',1,
                lambda ok:parent.statusBar().showMessage('Login filled' if ok else 'No matching visible login form.',4000))
        def import_file():
            import csv
            from PyQt6.QtWidgets import QFileDialog
            file,_=QFileDialog.getOpenFileName(d,'Choose browser password export','','CSV files (*.csv *.CSV)',options=QFileDialog.Option.DontUseNativeDialog)
            if not file or not state:return
            try:added,skipped=import_rows(file,state['items'])
            except (ValueError,OSError,csv.Error):
                hint.setText('Use a UTF-8 CSV under 8 MB with URL, username and password columns.')
                return
            if not added:
                hint.setText(f'No new HTTPS logins. Skipped {skipped}.');return
            if QMessageBox.question(d,'Import logins',f'Add {len(added)} logins to this device? Skipped {skipped} duplicate or unsupported rows. Existing passwords stay unchanged.')!=QMessageBox.StandardButton.Yes or not state:return
            if commit(state['items']+added):
                reload();hint.setText(f'Imported {len(added)}. Remove the unencrypted CSV after checking your logins.')
        imp=QPushButton('Import passwords from browser CSV…')
        imp.clicked.connect(import_file)
        f.addRow(imp)
        buttons=QHBoxLayout()
        def generate():
            secret.setText(''.join(secrets.choice(string.ascii_letters+string.digits+'!@#$%_-') for _ in range(24)))
            hint.setText('Generated. Save it before using it.')
        for title,fn in [('New',lambda:(rows.setCurrentRow(-1),user.clear(),secret.clear())),('Generate',generate),('Show / hide',lambda:secret.setEchoMode(QLineEdit.EchoMode.Normal if secret.echoMode()==QLineEdit.EchoMode.Password else QLineEdit.EchoMode.Password)),('Save',save),('Delete',delete),('Fill',fill),('Lock',d.reject)]:
            b=QPushButton(title);b.setAutoDefault(False);b.clicked.connect(fn);buttons.addWidget(b)
        f.addRow(buttons)
        if quick and site and parent.view()==view and origin(view.url())==site:
            search.setText(site)
            matches=[i for i,r in enumerate(state['items']) if r[0]==site]
            if quick=='fill':
                if len(matches)==1:
                    rows.setCurrentRow(matches[0])
                    fill()
                else:
                    hint.setText('Select an account and click Fill.' if matches else 'No matching login. Enter your credentials on the page and use Save login.')
            elif quick=='save':
                def offer(pair):
                    if not state or not d.isVisible() or view!=parent.view() or origin(view.url())!=site:return
                    if not isinstance(pair,list) or len(pair)!=2 or not all(isinstance(v,str) and v for v in pair):
                        hint.setText('Enter both fields before choosing Save login, or save manually here.')
                        return
                    user.setText(pair[0]);secret.setText(pair[1])
                    if QMessageBox.question(d,'Save login?',f'Save this login locally for {site}?')==QMessageBox.StandardButton.Yes and state:
                        save()
                        if state and [site,pair[0],pair[1]] in state['items']:d.accept()
                script=Path(__file__).with_name('fill.js').read_text()
                view.page().runJavaScript('('+script+')('+json.dumps(site)+',null,null,"save")',1,offer)
    go.clicked.connect(enter)
    def inactive(status):
        if status!=Qt.ApplicationState.ApplicationActive:d.reject()
    app=QApplication.instance()
    app.applicationStateChanged.connect(inactive)
    try:d.exec()
    finally:
        app.applicationStateChanged.disconnect(inactive)
        state.clear()
        lock.unlock()
