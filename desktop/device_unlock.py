# Copyright © 2026 Randall Coulter — GPL-3.0
"""Local, opt-in key protection for explicit Autofill only."""
import os, subprocess, secrets
from PyQt6.QtCore import QSaveFile,QIODevice
_session={}
def dpapi(data,protect):
    import ctypes as c
    from ctypes import wintypes as w
    class Blob(c.Structure):
        _fields_=[('size',w.DWORD),('data',c.c_void_p)]
    source=c.create_string_buffer(data)
    src=Blob(len(data),c.addressof(source))
    out=Blob()
    dll=c.WinDLL('crypt32',use_last_error=True)
    fn=dll.CryptProtectData if protect else dll.CryptUnprotectData
    fn.argtypes=[c.POINTER(Blob),c.c_void_p,c.c_void_p,c.c_void_p,c.c_void_p,w.DWORD,c.POINTER(Blob)]
    fn.restype=w.BOOL
    if not fn(c.byref(src),None,None,None,None,1,c.byref(out)):
        raise OSError('Windows protection unavailable')
    try:return c.string_at(out.data,out.size)
    finally:
        free=c.WinDLL('kernel32').LocalFree
        free.argtypes=[c.c_void_p];free.restype=c.c_void_p
        free(out.data)

def service(action,ident,value=None):
    args=['/usr/bin/secret-tool',action]
    if action=='store':args+=['--label=Aevora autofill']
    args+=['application','aegis-browser','autofill-id',ident.hex()]
    try:
        r=subprocess.run(args,input=value or b'',capture_output=True,timeout=12,check=True)
    except (OSError,subprocess.SubprocessError) as error:
        raise OSError('Keyring unavailable') from error
    return r.stdout.strip()

def mix(a,b):
    if len(a)!=32 or len(b)!=32:raise ValueError()
    return bytes(i^j for i,j in zip(a,b))

def save(path,key):
    ident=secrets.token_bytes(16)
    if os.name=='nt':
        data=b'W'+dpapi(key,True)
    else:
        part=secrets.token_bytes(32)
        service('store',ident,part.hex().encode())
        data=b'L'+ident+mix(key,part)
    f=QSaveFile(str(path))
    if not f.open(QIODevice.OpenModeFlag.WriteOnly) or f.write(data)!=len(data) or not f.commit():
        raise OSError('Could not save device data')
    _session.pop(path,None)

def load(path):
    if path in _session:return _session[path]
    data=path.read_bytes()
    if data[:1]==b'W' and os.name=='nt':return dpapi(data[1:],False)
    if data[:1]==b'L' and len(data)==49 and os.name!='nt':
        return mix(data[17:],bytes.fromhex(service('lookup',data[1:17]).decode('ascii')))
    raise ValueError()

def forget(path):
    _session.pop(path,None)
    if not path.exists():return
    data=path.read_bytes()
    path.unlink()
    if data[:1]==b'L' and len(data)==49:
        try:service('clear',data[1:17])
        except OSError:pass

def enabled(path):return path in _session or path.exists()
