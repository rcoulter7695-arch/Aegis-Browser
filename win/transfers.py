# Copyright 2026 Randall Coulter, GPL-3.0
from pathlib import Path
from tempfile import mkdtemp
from PyQt6.QtCore import QTimer,QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QPushButton,QTreeWidget,
    QTreeWidgetItem,QInputDialog,QFileDialog,QMessageBox,QLabel)

from PyQt6.QtCore import QStorageInfo,QSettings,QStandardPaths
from PyQt6.QtWidgets import QComboBox,QLineEdit,QCheckBox,QDialogButtonBox
from tempfile import TemporaryDirectory
import sys

class DownloadButton(QPushButton):
    """Draw over the existing icon without changing toolbar geometry."""
    def __init__(self,label):
        super().__init__(label)
        self.progress=None
        self.phase=0
        self.spin=QTimer(self)
        self.spin.setInterval(75)
        self.spin.timeout.connect(self.advance)
        self.reset=QTimer(self)
        self.reset.setSingleShot(True)
        self.reset.timeout.connect(lambda:self.display(None,'Downloads'))
    def advance(self):
        self.phase=(self.phase+18)%360
        self.update()
    def display(self,value,description):
        self.progress=value
        self.reset.stop()
        if value=='busy':
            if not self.spin.isActive():self.spin.start()
        else:self.spin.stop()
        if value in ('done','error','cancel'):self.reset.start(3500)
        self.setToolTip(description+' • Ctrl+J')
        self.setAccessibleDescription(description)
        self.update()
    def paintEvent(self,event):
        super().paintEvent(event)
        value=self.progress
        if value is None:return
        from PyQt6.QtGui import QPainter,QColor,QPen
        from PyQt6.QtCore import QRectF,Qt
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        box=QRectF((self.width()-25)/2,(self.height()-25)/2,25,25)
        p.setPen(QPen(QColor(110,151,170,95),2))
        p.drawEllipse(box)
        color={'error':'#f06960','cancel':'#97a8b6','paused':'#e6a439'}.get(value,'#18bfaa')
        p.setPen(QPen(QColor(color),2.4,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
        start=90-self.phase if value=='busy' else 90
        angle=80 if value=='busy' else max(5,round(360*value)) if isinstance(value,float) else 360
        p.drawArc(box,start*16,-angle*16)
        p.end()

def destination_folder(raw,expected=''):
    path=Path(raw.strip()).expanduser()
    if not path.is_absolute():
        raise ValueError('Enter a full folder path.')
    path=path.resolve()
    if not path.is_dir():
        raise ValueError('Folder unavailable. Mount the drive or create the folder in Browse.')
    disk=QStorageInfo(str(path))
    if not disk.isReady() or disk.isReadOnly():
        raise ValueError('Drive unavailable or read-only.')
    mount=disk.rootPath()
    if expected and mount!=expected:
        raise ValueError('The saved drive is not mounted at its previous location.')
    if sys.platform.startswith('linux') and mount=='/' and path.parts[1:2] in [('mnt',),('media',),('run',)]:
        raise ValueError('Mount the drive first. This path is on the system partition.')
    with TemporaryDirectory(dir=path,prefix='.aegis-check-'):pass
    return path,mount

class FolderPicker(QDialog):
    def __init__(self,parent,required=0,settings=None):
        super().__init__(parent)
        self.setWindowTitle('Torrent destination')
        self.setMinimumWidth(510)
        self.settings=settings if settings is not None else QSettings('Aegis','Browser')
        self.saved=self.settings.value('torrents/folder','')
        self.required=required
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel('Choose a drive or enter a full folder path'))
        self.drives=QComboBox()
        self.drives.addItem('Mounted drives…','')
        for v in QStorageInfo.mountedVolumes():
            root=v.rootPath()
            if not v.isReady() or v.isReadOnly() or not Path(root).is_dir():continue
            if root.startswith(('/sys/','/proc/','/dev/','/run/')) and not root.startswith('/run/media/'):continue
            self.drives.addItem(f'{root}   {v.name()}   •   {v.bytesAvailable()/2**30:.1f} GiB free',root)
        layout.addWidget(self.drives)
        row=QHBoxLayout()
        self.path=QLineEdit(self.saved or QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation))
        row.addWidget(self.path)
        browse=QPushButton('Browse…')
        browse.clicked.connect(self.browse)
        row.addWidget(browse)
        layout.addLayout(row)
        self.drives.activated.connect(lambda i:self.path.setText(self.drives.itemData(i)) if i else None)
        self.keep=QCheckBox('Remember this folder for future torrents')
        self.keep.setChecked(bool(self.saved))
        layout.addWidget(self.keep)
        layout.addWidget(QLabel('Each torrent gets its own subfolder. Uncheck to forget the saved path.'))
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    def browse(self):
        start=Path(self.path.text()).expanduser()
        folder=QFileDialog.getExistingDirectory(self,'Select or create a folder',str(start if start.is_dir() else Path.home()))
        if folder:self.path.setText(folder)
    def accept(self):
        raw=self.path.text().strip()
        try:
            folder,mount=destination_folder(raw,self.settings.value('torrents/mount','') if raw==self.saved else '')
            if self.required>QStorageInfo(str(folder)).bytesAvailable():
                raise ValueError('Not enough free space for this torrent.')
        except (ValueError,OSError,RuntimeError) as exc:
            QMessageBox.warning(self,'Choose another folder',str(exc).replace('<','‹'))
            return
        self.folder=str(folder)
        if self.keep.isChecked():
            self.settings.setValue('torrents/folder',self.folder)
            self.settings.setValue('torrents/mount',mount)
        else:
            self.settings.remove('torrents/folder')
            self.settings.remove('torrents/mount')
        self.settings.sync()
        super().accept()


def parameters(source):
    import libtorrent as lt
    if isinstance(source,Path):
        if source.stat().st_size>16*1024**2:raise ValueError('Metadata exceeds 16 MiB.')
        p=lt.load_torrent_buffer(source.read_bytes())
    else:
        if not source.lower().startswith('magnet:?'):raise ValueError('Expected a magnet link.')
        p=lt.parse_magnet_uri(source)
    p.flags &= ~(lt.torrent_flags.paused|lt.torrent_flags.auto_managed)
    p.flags |= lt.torrent_flags.duplicate_is_error
    return p

def make_session(local=False):
    import libtorrent as lt
    opts=dict(enable_ip_notifier=False,enable_upnp=False,enable_natpmp=False,enable_lsd=False,
              enable_dht=not local,ssrf_mitigation=True,listen_interfaces='127.0.0.1:0' if local else '0.0.0.0:0')
    return lt.session(opts)

def torrent_prefix(p):
    import hashlib
    hashes=p.ti.info_hashes() if p.ti else p.info_hashes
    identity=str(hashes.v1) if hashes.has_v1() else str(hashes.v2)
    return 'Aegis-'+hashlib.sha256(identity.encode()).hexdigest()[:16]+'-'

def check_partial(p,folder):
    path=Path(folder)
    if path.is_symlink() or not path.is_dir() or not path.name.startswith(torrent_prefix(p)):
        raise ValueError('Choose the Aegis subfolder created for this same torrent in 0.9.1 or newer.')
    import os
    for base,dirs,files in os.walk(path):
        for item in dirs+files:
            f=Path(base)/item
            if f.is_symlink() or (not f.is_dir() and (not f.is_file() or f.stat().st_nlink!=1)):
                raise ValueError('This folder contains links or special files.')
    return str(path.resolve())

class Transfers(QDialog):
    def __init__(self,parent):
        super().__init__(parent)
        self.setWindowTitle('Aevora • Downloads')
        self.resize(850,470)
        self.session=None
        self.jobs={}
        layout=QVBoxLayout(self)
        def buttons(actions):
            row=QHBoxLayout()
            for label,fn in actions:
                b=QPushButton(label)
                b.setAutoDefault(False)
                b.clicked.connect(lambda _,f=fn:f())
                row.addWidget(b)
            layout.addLayout(row)
        buttons([('Open .torrent…',self.pick),('Paste magnet link…',self.paste),('Torrent folder…',self.configure_folder)])
        buttons([('Resume from folder…',self.resume_disk),('Clear finished',self.clear_done)])
        self.settings=QSettings('Aegis','Browser')
        self.recall=QCheckBox('Remember partial torrent folders on this device')
        self.recall.setToolTip('Stores folder paths locally until completion. Uncheck to forget all paths. No magnet links are stored.')
        self.recall.setChecked(self.settings.value('partialRecall',False,type=bool))
        self.recall.toggled.connect(self.recall_changed)
        layout.addWidget(self.recall)
        self.tree=QTreeWidget()
        self.tree.setRootIsDecorated(False)
        self.tree.setHeaderLabels(['Download','Status','Progress','Speed','Time left'])
        self.tree.setColumnWidth(0,300)
        self.tree.setColumnWidth(1,160)
        layout.addWidget(self.tree)
        buttons([(name,lambda a=name:self.action(a)) for name in ('Pause','Resume','Cancel','Open folder')])
        layout.addWidget(QLabel('Closing this panel keeps transfers running. Quitting Aevora stops them and keeps partial torrent files.'))
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.setInterval(500)
    def recall_changed(self,on):
        self.settings.setValue('partialRecall',on)
        if not on:self.settings.remove('partialFolders')
        else:
            for kind,h,row,folder in self.jobs.values():
                if kind=='peer':self.remember_folder(folder)
        self.settings.sync()
    def remember_folder(self,folder):
        if self.settings.value('partialRecall',False,type=bool):
            self.settings.setValue('partialFolders/'+Path(folder).name[:23],str(folder))
            self.settings.sync()
    def remembered(self,p):
        if not self.settings.value('partialRecall',False,type=bool):return ''
        key='partialFolders/'+torrent_prefix(p)
        path=self.settings.value(key,'')
        if not path:return ''
        try:return check_partial(p,path)
        except (OSError,ValueError):return ''
    def clear_done(self):
        for key,(kind,h,row,folder) in list(self.jobs.items()):
            if kind=='done':
                self.tree.takeTopLevelItem(self.tree.indexOfTopLevelItem(row))
                del self.jobs[key]
    def resume_disk(self):
        choice=QMessageBox.question(self,'Resume torrent','Use the original magnet link? Choose No to open the original .torrent file.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No|QMessageBox.StandardButton.Cancel)
        if choice==QMessageBox.StandardButton.Cancel:return
        if choice==QMessageBox.StandardButton.Yes:
            source,ok=QInputDialog.getText(self,'Resume torrent','Original magnet link')
            if not ok or not source.strip():return
            source=source.strip()
        else:
            f=QFileDialog.getOpenFileName(self,'Original torrent','','Torrent files (*.torrent)')[0]
            if not f:return
            source=Path(f)
        try:
            p=parameters(source)
            folder=self.remembered(p)
            if folder:
                answer=QMessageBox.question(self,'Saved partial torrent','Use this folder?\n'+folder.replace('<','‹')+'\nChoose No to browse instead.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No|QMessageBox.StandardButton.Cancel)
                if answer==QMessageBox.StandardButton.Cancel:return
                if answer==QMessageBox.StandardButton.No:folder=''
            if not folder:folder=QFileDialog.getExistingDirectory(self,'Select the existing '+torrent_prefix(p)+'… folder',QSettings('Aegis','Browser').value('torrents/folder',''))
            if not folder:return
            if QMessageBox.question(self,'Resume torrent','Recheck files and resume sharing pieces? Peers may see your IP. Incomplete pieces can be overwritten.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
            self.start(p,folder,p.ti.name() if p.ti else p.name or 'Resuming',resume=True)
        except Exception as ex:QMessageBox.warning(self,'Resume failed',str(ex)[:210].replace('<','‹'))
    def panel(self):
        self.show()
        self.raise_()
        self.activateWindow()
    def configure_folder(self):
        picker=FolderPicker(self)
        picker.keep.setChecked(True)
        picker.exec()
    def pick(self):
        name=QFileDialog.getOpenFileName(self,'Open torrent','','Torrent files (*.torrent)')[0]
        if name:self.offer(Path(name))
    def paste(self):
        link,ok=QInputDialog.getText(self,'New torrent','Magnet link')
        if ok and link.strip():self.offer(link.strip())
    def offer(self,source):
        self.panel()
        try:
            p=parameters(source)
            name=p.ti.name() if p.ti else p.name or 'Magnet download'
            size=(' • %.2f GiB'%(p.ti.total_size()/1024**3)) if p.ti else ' • size unknown'
            if QMessageBox.question(self,'Start torrent?', 'Download via BitTorrent?\n'+name[:150].replace('<','‹')+size+
                '\n\nPeers can see your network IP. Aevora may upload pieces while downloading. Browser privacy settings do not hide this traffic.\n\nSelect a parent folder next. Files stay on disk.',
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
            picker=FolderPicker(self,p.ti.total_size() if p.ti else 0)
            if picker.exec():self.start(p,picker.folder,name)
        except Exception as exc:
            QMessageBox.warning(self,'Cannot start torrent',str(exc)[:200].replace('<','‹'))
    def start(self,p,folder,name,resume=False):
        p.save_path=check_partial(p,folder) if resume else mkdtemp(prefix=torrent_prefix(p),dir=folder)
        if self.session is None:self.session=make_session()
        try:h=self.session.add_torrent(p)
        except Exception:
            try:
                if not resume:Path(p.save_path).rmdir()
            except OSError:pass
            if not any(j[0]=='peer' for j in self.jobs.values()):self.session=None
            raise
        self.track('peer',h,name,p.save_path)
        self.remember_folder(p.save_path)
        return h
    def track(self,kind,h,name,folder):
        row=QTreeWidgetItem(self.tree,[name,'Starting','—','—'])
        row.setToolTip(0,str(folder))
        self.tree.setCurrentItem(row)
        self.jobs[id(row)]=(kind,h,row,folder)
        self.timer.start()
    def download(self,r):
        name=Path(r.suggestedFileName()).name or 'download'
        dest=QFileDialog.getSaveFileName(self.parent(),'Save download',str(Path(r.downloadDirectory())/name))[0]
        if not dest:r.cancel();return
        path=Path(dest)
        torrent=name.lower().endswith('.torrent') or r.mimeType().split(';')[0].strip().lower()=='application/x-bittorrent'
        r.setDownloadDirectory(str(path.parent))
        r.setDownloadFileName(path.name)
        r.accept()
        self.track('metadata' if torrent else 'web',r,path.name,path.parent)
        if torrent:self.panel()
        else:self.indicator()
    def indicator(self,result=None):
        button=getattr(self,'arrow',None)
        if button is None:return
        files=[h for kind,h,_,_ in self.jobs.values() if kind=='web']
        if not files:
            if result:
                button.display({'Complete':'done','Canceled':'cancel'}.get(result,'error'),'Download '+result.lower())
            return
        try:
            done=sum(max(0,h.receivedBytes()) for h in files)
            sizes=[h.totalBytes() for h in files]
            paused=sum(h.isPaused() for h in files)
        except RuntimeError:return
        note=str(len(files))+(' download' if len(files)==1 else ' downloads')
        if paused:note+=' • '+str(paused)+' paused'
        if min(sizes)>0:
            value=min(1.0,done/sum(sizes))
            note+=' • '+str(int(100*value))+'%'
        else:
            value='busy'
            note+=' • %.1f MiB received'%(done/1048576)
        button.display('paused' if paused==len(files) else value,note)
    def finish(self,key,status):
        kind,h,row,folder=self.jobs[key]
        if kind=='peer':
            self.session.remove_torrent(h)
            keyname='partialFolders/'+Path(folder).name[:23]
            if status in ('Complete','Canceled') and self.settings.value(keyname,'')==str(folder):
                self.settings.remove(keyname)
        row.setText(4,'—')
        self.jobs[key]=('done',None,row,folder)
        row.setText(1,status)
        row.setText(3,'—')
        if status=='Complete':row.setText(2,'100%')
        if not any(j[0]=='peer' for j in self.jobs.values()):self.session=None
        if kind=='web':self.indicator(status)
        if all(j[0]=='done' for j in self.jobs.values()):self.timer.stop()
    def action(self,a):
        key=id(self.tree.currentItem())
        if key not in self.jobs:return
        kind,h,row,folder=self.jobs[key]
        if a=='Open folder':QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)));return
        if not h:return
        if a=='Cancel':
            if kind!='peer':h.cancel()
            self.finish(key,'Canceled')
        elif a=='Pause':h.pause()
        else:h.resume()
    def refresh(self):
        for key,(kind,h,row,folder) in list(self.jobs.items()):
            if kind=='done':continue
            try:
                if kind=='peer':
                    s=h.status()
                    if s.errc.value():self.finish(key,'Error');row.setToolTip(1,s.errc.message());continue
                    if s.is_seeding or s.is_finished:self.finish(key,'Complete');continue
                    if s.name:row.setText(0,s.name)
                    row.setText(1,'Paused' if s.paused else 'Downloading' if s.has_metadata else 'Finding peers')
                    row.setText(2,'%.1f%%'%(100*s.progress))
                    row.setText(3,'%.1f KiB/s'%(s.download_rate/1024))
                    left=max(0,s.total_wanted-s.total_wanted_done)
                    rate=s.download_payload_rate
                    seconds=left//rate if rate else 0
                    row.setText(4,('%dh %02dm'%(seconds//3600,seconds//60%60) if seconds>=3600 else '%dm %02ds'%(seconds//60,seconds%60)) if left and rate and not s.paused else '—')
                elif h.state()==h.DownloadState.DownloadInterrupted and h.isPaused():
                    row.setText(1,'Interrupted')
                    row.setToolTip(1,h.interruptReasonString())
                elif h.isFinished():
                    ok=h.state()==h.DownloadState.DownloadCompleted
                    self.finish(key,'Complete' if ok else 'Stopped')
                    if ok and kind=='metadata':
                        path=Path(folder)/h.downloadFileName()
                        QTimer.singleShot(0,lambda p=path:self.offer(p))
                else:
                    row.setText(1,'Paused' if h.isPaused() else 'Downloading')
                    row.setText(2,'%.1f%%'%(100*h.receivedBytes()/h.totalBytes()) if h.totalBytes()>0 else '%d KiB'%(h.receivedBytes()//1024))
            except RuntimeError:self.finish(key,'Stopped')
        self.indicator()
    def shutdown(self):
        if not self.timer.isActive():return True
        if QMessageBox.question(self.parent(),'Quit Aevora?','Stop all downloads? Partial torrent files will remain. To resume a torrent later, keep the original link or .torrent file and use Resume from folder.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return False
        self.timer.stop()
        for kind,h,_,_ in self.jobs.values():
            if kind=='peer':self.session.remove_torrent(h)
            elif h:h.cancel()
        self.jobs.clear()
        self.session=None
        return True
