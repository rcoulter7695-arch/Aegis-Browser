# Copyright © 2026 Randall Coulter — GPL-3.0
from pathlib import Path
import os,json,sqlite3,hashlib,re
from contextlib import closing
from html.parser import HTMLParser
from PyQt6.QtCore import QUrl

def profiles():
    home=Path.home()
    if os.name=='nt':
        base=Path(os.environ['LOCALAPPDATA'])
        roots={'Brave':base/'BraveSoftware/Brave-Browser/User Data','Chrome':base/'Google/Chrome/User Data',
               'Edge':base/'Microsoft/Edge/User Data','Chromium':base/'Chromium/User Data','Vivaldi':base/'Vivaldi/User Data'}
        firefox=[Path(os.environ['APPDATA'])/'Mozilla/Firefox/Profiles']
    else:
        base=Path(os.getenv('XDG_CONFIG_HOME',home/'.config'))
        roots={'Brave':base/'BraveSoftware/Brave-Browser','Chrome':base/'google-chrome',
               'Edge':base/'microsoft-edge','Chromium':base/'chromium','Vivaldi':base/'vivaldi',
               'Brave Flatpak':home/'.var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser',
               'Chrome Flatpak':home/'.var/app/com.google.Chrome/config/google-chrome'}
        firefox=[home/'.mozilla/firefox',base/'mozilla/firefox',home/'snap/firefox/common/.mozilla/firefox',home/'.var/app/org.mozilla.firefox/.mozilla/firefox']
    found={}
    for name,root in list(roots.items())+[('Firefox',r) for r in firefox]:
        try:
            for path in sorted(root.glob('*/places.sqlite' if name=='Firefox' else '*/Bookmarks')):
                if path.is_file() and not path.is_symlink():
                    found[path]=name+'  •  '+path.parent.name
        except OSError:continue
    return found

def web_url(s):
    if not isinstance(s,str) or len(s)>16384 or not re.match(r'^https?://',s,re.I): return None
    if any(c in s for c in ['\\','\r','\n','\t','\x00']):return None
    u=QUrl(s,QUrl.ParsingMode.StrictMode)
    if not u.isValid() or not u.host() or u.userInfo():return None
    u.setScheme('https')
    return u

class Export(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.href=None
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.href=dict(attrs).get('href');self.text=[]
    def handle_data(self,s):
        if self.href:self.text.append(s)
    def handle_endtag(self,tag):
        if tag=='a' and self.href:
            self.links.append((self.href,''.join(self.text)))
            self.href=None

def read(path):
    if path.name=='places.sqlite':
        with closing(sqlite3.connect(path.absolute().as_uri()+'?mode=ro',uri=True,timeout=.4)) as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('PRAGMA trusted_schema=OFF')
            yield from db.execute('SELECT p.url,b.title FROM moz_bookmarks b JOIN moz_places p ON b.fk=p.id WHERE b.type=1')
        return
    if path.stat().st_size>32000000:raise ValueError('File too large')
    data=path.read_text(encoding='utf-8-sig')
    if path.name!='Bookmarks':
        parser=Export()
        parser.feed(data)
        parser.close()
        yield from parser.links
        return
    stack=list(json.loads(data)['roots'].values())
    while stack:
        node=stack.pop()
        if node.get('type')=='url':yield node.get('url'),node.get('name')
        else:stack.extend(node.get('children',[]))

def merge(paths,existing,seen=()):
    result=existing.copy()
    def key(url):return url.adjusted(QUrl.UrlFormattingOption.NormalizePathSegments).toString(QUrl.ComponentFormattingOption.FullyEncoded)
    def identity(url):
        if not url.path():url.setPath('/')
        return hashlib.sha256(key(url).encode()).hexdigest()
    known={identity(u) for link in existing if (u:=web_url(link))}
    scanned=set()
    errors=[]
    skipped=0
    for path in paths:
        try:
            for link,title in read(path):
                url=web_url(link)
                if not url:skipped+=1;continue
                address=key(url)
                marker=identity(url)
                scanned.add(marker)
                if marker in known or marker in seen:skipped+=1;continue
                known.add(marker)
                result[address]=(str(title or '').strip() or address)[:1024]
        except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,AttributeError,RecursionError,AssertionError):
            errors.append(path)
    return result,skipped,errors,scanned
