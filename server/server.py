# Copyright © 2026 Randall Coulter — GPL-3.0
"""Private Aegis sync relay. Only expose behind an HTTPS reverse proxy."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from contextlib import closing
import sqlite3,os,re,hashlib,json,secrets,base64,threading,time
LIMIT=4000000
class Relay(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,body=None):
        data=json.dumps(body or {}).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        if self.path!='/v1/sync':return self.reply(404)
        self.connection.settimeout(18)
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=LIMIT:return self.reply(413)
            msg=json.loads(self.rfile.read(n))
            user,auth,op=msg['user'],msg['auth'],msg['op']
            if not re.fullmatch('[a-z0-9_.-]{3,48}',user) or not re.fullmatch('[0-9a-f]{64}',auth):return self.reply(400)
            proof=hashlib.sha256(auth.encode()).digest()
            if op in ('create','write'):
                blob=msg['blob']
                if not isinstance(blob,str) or len(base64.b64decode(blob,validate=True))<28:return self.reply(400)
            elif op!='read':return self.reply(400)
            with closing(sqlite3.connect(self.server.db,timeout=5)) as db:
                if op=='create':
                    if not secrets.compare_digest(msg.get('invite','').encode(),self.server.invite):return self.reply(403)
                    with db:db.execute('INSERT INTO vault VALUES(?,?,1,?)',(user,proof,blob))
                    return self.reply(201,{'rev':1})
                row=db.execute('SELECT proof,rev,blob FROM vault WHERE user=?',(user,)).fetchone()
                if not row or not secrets.compare_digest(row[0],proof):return self.reply(401)
                if op=='read':return self.reply(200,{'rev':row[1],'blob':row[2]})
                if type(msg['rev'])!=int or msg['rev']!=row[1]:return self.reply(409)
                with db:
                    changed=db.execute('UPDATE vault SET rev=rev+1,blob=? WHERE user=? AND rev=?',(blob,user,row[1])).rowcount
                return self.reply(200,{'rev':row[1]+1}) if changed else self.reply(409)
        except sqlite3.IntegrityError:return self.reply(409)
        except (ValueError,KeyError,TypeError,AttributeError,RecursionError):return self.reply(400)
        except sqlite3.Error:return self.reply(503)

def make_server(address,db,invite):
    if len(invite)<20:raise ValueError('Set AEGIS_INVITE to a random code of at least 20 characters')
    with closing(sqlite3.connect(db)) as con:
        con.execute('CREATE TABLE IF NOT EXISTS vault(user TEXT PRIMARY KEY,proof BLOB,rev INTEGER,blob TEXT)')
    http=ThreadingHTTPServer(address,Relay)
    http.db=db
    http.invite=invite.encode()
    return http
if __name__=='__main__':
    os.umask(0o077)
    make_server((os.getenv('BIND','127.0.0.1'),8787),os.getenv('DB','aegis.sqlite'),os.environ['AEGIS_INVITE']).serve_forever()
