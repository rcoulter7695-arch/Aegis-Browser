# Copyright © 2026 Randall Coulter — GPL-3.0
import os,ssl,json,base64,hashlib,hmac,http.client,re
from urllib.parse import urlsplit
import certifi
from Cryptodome.Cipher import AES

class Problem(Exception):pass
class Conflict(Problem):pass
def account(server,user,password):
    user=user.lower().strip()
    if not re.fullmatch('[a-z0-9_.-]{3,48}',user):raise Problem('Use 3–48 letters, numbers, dots, hyphens or underscores.')
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+(?::[0-9]{1,5})?',server):raise Problem('Enter the HTTPS server origin without a path.')
    if not 14<=len(password)<=256:raise Problem('Use a unique passphrase of 14–256 characters.')
    master=hashlib.pbkdf2_hmac('sha256',password.encode(),('Aegis1|'+server+'|'+user).encode(),600000,32)
    derive=lambda label:hmac.digest(master,label,'sha256')
    return server,user,derive(b'auth').hex(),derive(b'vault')
def encrypt(key,values):
    nonce=os.urandom(12)
    cipher=AES.new(key,AES.MODE_GCM,nonce=nonce)
    data,tag=cipher.encrypt_and_digest(json.dumps(values,ensure_ascii=False).encode())
    return base64.b64encode(nonce+data+tag).decode()
def decrypt(key,blob):
    raw=base64.b64decode(blob,validate=True)
    cipher=AES.new(key,AES.MODE_GCM,nonce=raw[:12])
    return validate(json.loads(cipher.decrypt_and_verify(raw[12:-16],raw[-16:])))
def validate(values):
    if not isinstance(values,dict):raise Problem('Unexpected sync format.')
    for k,v in values.items():
        if not isinstance(v,str):raise Problem('Invalid value.')
        if k.startswith('link:') or k=='home':
            url=v if k=='home' else k[5:]
            u=urlsplit(url)
            if not url.startswith('https://') or not u.hostname or '@' in u.netloc or '\\' in url or any(ord(c)<33 for c in url):raise Problem('Invalid saved URL.')
        elif k=='zoom' and v.isdigit() and 50<=int(v)<=200:continue
        elif k in ('startup','newtab','ads','js','images') and v in ('true','false'):continue
        else:raise Problem('Unknown setting. Update Aevora.')
    return values

def request(session,op,**kwargs):
    server,user,auth,_=session
    payload=json.dumps(dict(user=user,auth=auth,op=op,**kwargs)).encode()
    if len(payload)>4000000:raise Problem('Sync vault too large.')
    c=http.client.HTTPSConnection(urlsplit(server).netloc,timeout=15,context=ssl.create_default_context(cafile=certifi.where()))
    try:
        c.request('POST','/v1/sync',payload,{'Content-Type':'application/json'})
        response=c.getresponse()
        status=response.status
        if status==409:raise Conflict('Username taken.' if op=='create' else 'Sync conflict. Try again.')
        if status==403:raise Problem('Check your server invitation code.')
        if status==401:raise Problem('Check your username, password and server address.')
        if status not in (200,201):raise Problem('Sync server returned HTTP '+str(status))
        return json.loads(response.read(4000001))
    finally:c.close()

def combine(local,base,remote):
    result=remote.copy()
    for key in set(local)|set(base or {}):
        if base is None:
            if key in remote:continue
        elif base.get(key)==local.get(key):continue
        if key in local:result[key]=local[key]
        else:result.pop(key,None)
    return result

def exchange(session,local,base,invite=None):
    key=session[3]
    validate(local)
    if invite is not None:
        request(session,'create',invite=invite,blob=encrypt(key,local))
        return local
    for attempt in range(3):
        reply=request(session,'read')
        remote=decrypt(key,reply['blob'])
        merged=combine(local,base,remote)
        if remote==merged:return merged
        try:
            request(session,'write',rev=reply['rev'],blob=encrypt(key,merged))
            return merged
        except Conflict:continue
    raise Conflict('Concurrent changes. Try again.')
