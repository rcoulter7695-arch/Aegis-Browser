from importer import *
from tempfile import TemporaryDirectory
from unittest.mock import patch

def check():
    with TemporaryDirectory() as root:
        base=Path(root)
        with patch.dict(os.environ,{'HOME':root,'XDG_CONFIG_HOME':root,'LOCALAPPDATA':root,'APPDATA':root}):
            brave=base/'BraveSoftware/Brave-Browser'/('User Data' if os.name=='nt' else '')/'Default/Bookmarks'
            brave.parent.mkdir(parents=True)
            brave.write_text(json.dumps({'roots':{'bar':{'children':[{'type':'url','url':'http://example.org','name':'new'},{'type':'folder','children':[{'type':'url','url':'https://brave.com/','name':'Brave'}]}]}}}))
            ff=base/('Mozilla/Firefox/Profiles' if os.name=='nt' else '.mozilla/firefox')/'user/places.sqlite'
            ff.parent.mkdir(parents=True)
            with closing(sqlite3.connect(ff)) as conn:
                conn.executescript("CREATE TABLE moz_places(id,url); CREATE TABLE moz_bookmarks(fk,type,title); INSERT INTO moz_places VALUES(1,'https://mozilla.org'),(2,'https://history.example'); INSERT INTO moz_bookmarks VALUES(1,1,'Mozilla');")
            assert brave in profiles() and ff in profiles()
            html=base/'export.html'
            html.write_text('<A HREF="https://example.com">A &amp; B</A><a href="javascript:alert(1)">no</a>')
            paths=[brave,ff,html]
            original={'https://example.org/':'keep'}
            links,skip,errors,seen=merge(paths,original)
            assert not errors and len(links)==4 and skip==2 and links['https://example.org/']=='keep'
            assert links['https://example.com']=='A & B' and 'https://history.example' not in links
            assert merge(paths,links)[0]==links
            del links['https://example.com']
            assert merge(paths,links,seen)[0]==links
            html.write_text('<a href="https://new.example/">Fresh</a>')
            assert merge(paths,links,seen)[0]['https://new.example/']=='Fresh'
            assert not any(web_url(s) for s in ('file:///tmp/t','--no-sandbox','https://a:b@example.org','javascript:x'))
            assert web_url('http://example.org/a?b=1#z').toString()=='https://example.org/a?b=1#z'
if __name__=='__main__':
    check()
    print('Import checks passed')
