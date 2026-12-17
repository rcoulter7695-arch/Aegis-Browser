# Copyright © 2026 Randall Coulter — GPL-3.0
import os,re,sys,shutil,subprocess,threading
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from PyQt6.QtCore import Qt,QUrl,pyqtSignal
from PyQt6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,
    QSlider,QMenu,QMessageBox,QLineEdit)
from PyQt6.QtGui import QKeySequence,QShortcut

def canonical(raw):
    try:
        u=urlsplit(raw.strip())
        if u.scheme!='https' or u.username is not None or u.port not in (None,443):return None
        path=u.path.rstrip('/')
        if u.hostname=='youtu.be':vid=path[1:]
        elif u.hostname in ('youtube.com','www.youtube.com','m.youtube.com','music.youtube.com','www.youtube-nocookie.com','youtube-nocookie.com'):
            if path=='/watch':vid=parse_qs(u.query).get('v',[''])[0]
            elif path.startswith(('/shorts/','/embed/','/live/')):vid=path.split('/',2)[-1]
            else:return None
        else:return None
        if re.fullmatch(r'[a-zA-Z0-9_-]{11}',vid):return 'https://www.youtube.com/watch?v='+vid
    except (ValueError,IndexError):pass
    return None

def allowed_stream(raw):
    try:
        u=urlsplit(raw)
        return u.scheme=='https' and u.username is None and u.port in (None,443) and (u.hostname or '').endswith('.googlevideo.com')
    except (ValueError,AttributeError):return False

def extract(url):
    from yt_dlp import YoutubeDL
    if canonical(url)!=url:raise ValueError()
    class Quiet:
        def debug(self,*a,**kw):pass
        warning=error=debug
    opts={'quiet':True,'logger':Quiet(),'noplaylist':True,'cachedir':False,
          'socket_timeout':12,'retries':1,'extractor_retries':1,'skip_download':True,
          'format':'best[protocol=https][vcodec!=none][acodec!=none]',
          'allow_unplayable_formats':False,'remote_components':set()}
    with YoutubeDL(opts) as ydl:
        result=ydl.extract_info(url,download=False)
        if not result or result.get('is_live') or not allowed_stream(result.get('url','')):raise ValueError()
        return result['url'],str(result.get('title') or 'Aevora Player')

def external(mode,url):
    if canonical(url)!=url:raise ValueError()
    if mode=='mpv':
        exe=shutil.which('mpv')
        if not exe or not shutil.which('yt-dlp'):return None
        return [exe,'--no-config','--ytdl=yes','--',url]
    return None

class Player(QDialog):
    resolved=pyqtSignal(object)
    def __init__(self,parent,url):
        super().__init__(parent)
        from PyQt6.QtMultimedia import QAudioOutput,QMediaPlayer
        from PyQt6.QtMultimediaWidgets import QVideoWidget
        self.setWindowTitle('Aevora Player')
        self.resize(870,540)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.video=QVideoWidget()
        self.media=QMediaPlayer(self);self.audio=QAudioOutput(self)
        self.media.setAudioOutput(self.audio);self.media.setVideoOutput(self.video)
        self.audio.setVolume(.7)
        layout=QVBoxLayout(self)
        self.status=QLabel('Looking for a playable video stream…')
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True);self.status.setMaximumHeight(65)
        layout.addWidget(self.status);layout.addWidget(self.video,1)
        self.seek=QSlider(Qt.Orientation.Horizontal);self.seek.setRange(0,0)
        self.seek.setAccessibleName('Playback position')
        layout.addWidget(self.seek)
        self.seek.sliderReleased.connect(lambda:self.media.setPosition(self.seek.value()))
        self.media.durationChanged.connect(lambda ms:self.seek.setRange(0,max(0,min(ms,2147483647))))
        self.media.positionChanged.connect(lambda ms:None if self.seek.isSliderDown() else self.seek.setValue(ms))
        row=QHBoxLayout();layout.addLayout(row)
        def button(label,fn):
            b=QPushButton(label);b.clicked.connect(fn);b.setAutoDefault(False);row.addWidget(b);return b
        self.toggle=button('Play',self.play_pause);self.toggle.setEnabled(False)
        self.media.playbackStateChanged.connect(lambda state:self.toggle.setText('Pause' if self.media.isPlaying() else 'Play'))
        row.addWidget(QLabel('Volume'))
        volume=QSlider(Qt.Orientation.Horizontal);volume.setRange(0,100);volume.setValue(70)
        volume.setAccessibleName('Volume');volume.valueChanged.connect(lambda n:self.audio.setVolume(n/100))
        row.addWidget(volume)
        button('Full screen',lambda:self.video.setFullScreen(True))
        button('Open in browser',lambda:(self.close(),parent.view().setUrl(QUrl(url))))
        button('Close',self.close)
        QShortcut(QKeySequence('Space'),self).activated.connect(self.play_pause)
        QShortcut(QKeySequence('Escape'),self.video).activated.connect(lambda:self.video.setFullScreen(False))
        self.media.errorOccurred.connect(lambda *_:self.fail())
        self.resolved.connect(self.load)
        def worker():
            try:data=extract(url)
            except Exception:data=None
            try:self.resolved.emit(data)
            except RuntimeError:pass
        threading.Thread(target=worker,daemon=True).start()
    def play_pause(self):
        if self.media.isPlaying():self.media.pause()
        elif self.toggle.isEnabled():self.media.play()
    def load(self,data):
        if not data:self.fail();return
        self.status.setText(data[1]);self.setWindowTitle(data[1][:100]+' • Aevora Player')
        self.toggle.setEnabled(True);self.media.setSource(QUrl(data[0]));self.media.play()
    def fail(self):
        self.status.setText('No playable stream. Try updating Deno, or using browser playback.')
        self.toggle.setEnabled(False)
    def done(self,result):
        self.media.stop()
        super().done(result)
    def closeEvent(self,e):
        self.media.stop()
        super().closeEvent(e)

class VideoOptions:
    def install_video_menu(self,bar):
        b=QPushButton('Video')
        b.setStyleSheet('QPushButton{padding-right:20px}')
        b.setToolTip('Play a YouTube link • Ctrl+Shift+Y')
        menu=QMenu(b)
        menu.setStyleSheet('QMenu{background:#182834;color:white;padding:6px}QMenu::item{padding:9px 16px}QMenu::item:selected{background:#28544e}')
        menu.addAction('Aevora Player (beta)',lambda:self.play_video('native'))
        menu.addAction('Open in mpv',lambda:self.play_video('mpv'))
        b.setMenu(menu);bar.addWidget(b)
        QShortcut(QKeySequence('Ctrl+Shift+Y'),self).activated.connect(lambda:self.play_video('native'))
    def play_video(self,mode):
        current=canonical(self.view().url().toString())
        typed=canonical(self.address.text())
        url=typed or current
        if not url:
            from PyQt6.QtWidgets import QInputDialog
            raw,ok=QInputDialog.getText(self,'Play video','Paste a YouTube video link')
            if not ok:return
            url=canonical(raw)
        if not url:
            QMessageBox.information(self,'Video','Enter a YouTube watch, Shorts, live or youtu.be link.');return
        if mode=='native':
            try:
                player=Player(self,url)
                player.show()
            except (ImportError,OSError,RuntimeError):
                QMessageBox.warning(self,'Video','Aevora Player could not start. Try mpv.');return
        else:
            try:
                args=external(mode,url)
                if args:
                    env=os.environ.copy()
                    for key in list(env):
                        if key.startswith(('QT_','QTWEBENGINE','PYTHON')):env.pop(key,None)
                    subprocess.Popen(args,env=env,cwd=str(Path.home()),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                else:raise FileNotFoundError()
            except OSError:
                QMessageBox.information(self,'Player unavailable','Install both mpv and yt-dlp to use this option.');return
        if current==url:self.view().page().runJavaScript("document.querySelectorAll('video').forEach(v=>v.pause())")
