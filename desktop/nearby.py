# Copyright © 2026 Randall Coulter — GPL-3.0
"""Opt-in local sync. One desktop accepts connections on one private IPv4 address."""
import base64,hashlib,hmac,ipaddress,json,os,re,socket,struct,threading
import vault
PORT=46318
LIMIT=8000000
NETS=[ipaddress.ip_network(s) for s in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16')]
def private(addr):
    try:return any(ipaddress.IPv4Address(addr) in net for net in NETS)
    except ValueError:return False
def make_code(ip,secret=None):
    if not private(ip):raise ValueError('Choose a private LAN address')
    return 'AEGIS1:'+ip+':'+(secret or os.urandom(32)).hex()
def parse(code):
    version,ip,key=code.strip().split(':')
    if version!='AEGIS1' or not private(ip) or not re.fullmatch('[0-9a-f]{64}',key):raise ValueError('Invalid pairing code')
    return ip,bytes.fromhex(key)
def read(s,count):
    data=bytearray()
    while len(data)<count:
        piece=s.recv(count-len(data))
        if not piece:raise ConnectionError()
        data.extend(piece)
    return bytes(data)
def keys(secret,server,client):
    return [hmac.digest(secret,tag+server+client,'sha256') for tag in (b'Aegis/1/request',b'Aegis/1/response')]
def send(s,key,obj):
    b=vault.encrypt(key,obj).encode('ascii')
    if len(b)>LIMIT:raise ValueError('Too large')
    s.sendall(struct.pack('!I',len(b))+b)
def receive(s,key):
    n=struct.unpack('!I',read(s,4))[0]
    if not 36<=n<=LIMIT:raise ValueError()
    raw=base64.b64decode(read(s,n),validate=True)
    cipher=vault.AES.new(key,vault.AES.MODE_GCM,nonce=raw[:12])
    return json.loads(cipher.decrypt_and_verify(raw[12:-16],raw[-16:]))
def exchange(code,local,base):
    ip,secret=parse(code)
    with socket.create_connection((ip,PORT),timeout=9) as s:
        server=read(s,32)
        client=os.urandom(32)
        s.sendall(client)
        req,res=keys(secret,server,client)
        send(s,req,{'local':vault.validate(local),'base':base})
        return vault.validate(receive(s,res))
class Host:
    def __init__(self,code,apply):
        self.ip,self.secret=parse(code)
        self.apply=apply
        self.listener=socket.socket()
        self.listener.settimeout(.5)
        if os.name=='nt':self.listener.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        else:self.listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.listener.bind((self.ip,PORT))
        self.listener.listen(6)
        self.closed=False
        self.slots=threading.BoundedSemaphore(4)
        threading.Thread(target=self.listen,daemon=True).start()
    def close(self):
        self.closed=True
        self.listener.close()
    def listen(self):
        while not self.closed:
            try:s,addr=self.listener.accept()
            except socket.timeout:continue
            except OSError:return
            if not private(addr[0]) or not self.slots.acquire(False):s.close();continue
            threading.Thread(target=self.handle,args=(s,),daemon=True).start()
    def handle(self,s):
        try:
            with s:
                s.settimeout(8)
                server=os.urandom(32)
                s.sendall(server)
                req,res=keys(self.secret,server,read(s,32))
                data=receive(s,req)
                local=vault.validate(data['local'])
                base=data['base']
                if base is not None:vault.validate(base)
                if not self.closed:
                    result=self.apply(self,local,base)
                    if result is not None:send(s,res,vault.validate(result))
        except (OSError,ValueError,KeyError,TypeError,vault.Problem,RuntimeError,RecursionError):pass
        finally:self.slots.release()
