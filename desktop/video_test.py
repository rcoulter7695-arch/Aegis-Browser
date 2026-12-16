from aegis import *
from PyQt6.QtCore import QEventLoop,QTimer
from PyQt6.QtTest import QTest
import tempfile,aegis
app=QApplication(['Aegis'])
temp=tempfile.TemporaryDirectory()
aegis.QSettings=lambda *args:QSettings(temp.name+'/prefs.ini',QSettings.Format.IniFormat)
aegis.QSettings().setValue('startup',False)
w=Window()
v=QWebEngineView()
v.setPage(QWebEnginePage(w.profile,v))
v.resize(600,400);v.show()
def js(code):
    values=[]
    v.page().runJavaScript(code,lambda x:values.append(x))
    for i in range(200):
        if values:return values[0]
        QTest.qWait(10)
    raise RuntimeError('JS timed out')
def load(host):
    v.setHtml("""<html><body><div class="html5-video-player ad-showing" id="movie_player"><button class="ytp-skip-ad-button" onclick="hits++" disabled>Skip</button></div>
    <script>window.hits=0;var ytInitialPlayerResponse={videoDetails:{videoId:"keep"},adPlacements:[1],adSlots:[1],playerAds:[1],streamingData:{id:"normal"}};</script></body></html>""",QUrl('https://'+host+'/watch?v=test'))
    QTest.qWait(650)
    print(host,js('[location.hostname,window.__aegisVideo062,window.hits,ytInitialPlayerResponse.adPlacements.length]'),flush=True)
    assert js('location.hostname')==host
load('www.youtube.com')
assert js('ytInitialPlayerResponse.adPlacements.length+ytInitialPlayerResponse.playerAds.length+ytInitialPlayerResponse.adSlots.length')==0
assert js('ytInitialPlayerResponse.streamingData.id')=='normal'
assert js('hits')==0
js('document.querySelector("button").disabled=false')
QTest.qWait(550)
assert js('hits')==1
js('document.querySelector("#movie_player").classList.remove("ad-showing")')
QTest.qWait(1400)
assert js('hits')==1
js("""const box=document.querySelector('#movie_player');
const clip=document.createElement('video');box.appendChild(clip);
clip.playbackRate=1.25;
Object.defineProperties(clip,{duration:{value:30,configurable:true},readyState:{value:3}});
ytInitialPlayerResponse.videoDetails={videoId:'test',lengthSeconds:'600'};
document.querySelector('button').remove();box.classList.add('ad-showing');""")
QTest.qWait(200)
assert js("clip.muted && clip.playbackRate===16 && getComputedStyle(clip).opacity==='0'")
js("box.classList.remove('ad-showing')")
QTest.qWait(100)
assert js("!clip.muted && clip.playbackRate===1.25 && getComputedStyle(clip).opacity==='1'")
js("clip.muted=true;Object.defineProperty(clip,'duration',{value:600});box.classList.add('ad-interrupting')")
QTest.qWait(200)
assert js("clip.muted && clip.playbackRate===1.25 && clip.currentTime===0")
js("box.classList.remove('ad-interrupting')")
QTest.qWait(100)
assert js("clip.muted && clip.playbackRate===1.25 && !clip.hasAttribute('data-aegis-ad')")
load('m.youtube.com')
assert js('ytInitialPlayerResponse.playerAds.length')==0
load('www.youtube.com.example.org')
assert js('ytInitialPlayerResponse.playerAds.length')==1
base=QUrl('https://www.youtube.com/')
assert w.guard.denies(QUrl('https://www.youtube.com/pagead/ads'),base,'xhr')
assert not w.guard.denies(QUrl('https://www.youtube.com/youtubei/v1/player'),base,'xhr')
assert not w.guard.denies(QUrl('https://test.googlevideo.com/videoplayback?id=fixture'),base,'media')
w.prefs.setValue('ytfilter',False);w.apply_settings()
load('www.youtube.com')
assert js('ytInitialPlayerResponse.playerAds.length')==1
v.close();v.deleteLater()
QTimer.singleShot(100,app.quit)
app.exec()
print('Video tests passed')
