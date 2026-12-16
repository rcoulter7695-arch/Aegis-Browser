"""Exercise late injection of the Android script on a synthetic mobile page using Qt."""
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl
from PyQt6.QtTest import QTest
app=QApplication(["Aegis"])
view=QWebEngineView()
view.show()
def js(script):
    result=[]
    view.page().runJavaScript(script,result.append)
    for _ in range(100):
        if result:return result[0]
        QTest.qWait(20)
    raise TimeoutError()
view.setHtml('<div id="movie_player" class="html5-video-player ad-showing"><video></video></div>',QUrl('https://m.youtube.com/watch?v=fixture'))
QTest.qWait(500)
assert js('location.hostname')=='m.youtube.com'
script=Path('assets/youtube.js').read_text()
js(script)
js(script)
assert js("document.querySelector('video').muted && document.querySelectorAll('[data-aegis-ad]').length===1")
js("""window.hits=0;const b=document.createElement('button');b.className='ytp-ad-skip-button-mobile';b.textContent='Skip';b.onclick=()=>hits++;document.querySelector('#movie_player').appendChild(b)""")
QTest.qWait(500)
assert js('hits')==1
js("document.querySelector('#movie_player').classList.remove('ad-showing')")
QTest.qWait(150)
assert js("!document.querySelector('video').muted && !document.querySelector('[data-aegis-ad]')")
view.close()
print('Mobile fixture passed')
