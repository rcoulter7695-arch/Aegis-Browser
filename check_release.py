import io,sys,tempfile,time,base64,subprocess
from pathlib import Path
from release_check import verify,stage
root=Path(sys.argv[-1])
feed=(root/'aegis.feed').read_bytes()
key=(root/'desktop/channel.txt').read_text().split()[1]
assert verify(feed,key,31)[:2]==(32,'1.0.0')
def reject(fn,*args):
    try:fn(*args)
    except (ValueError,TypeError):return
    raise AssertionError('Accepted invalid input')
reject(verify,feed,key,33)
reject(verify,feed[:-3]+b'ee\n',key,31)
reject(verify,b'broken',key,31)
expired=feed.split(b'\n',1)[1].split()
expired[3]=b'1'
body=b' '.join(expired)
sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(root/'test.pem')],input=body)
bad=base64.b64encode(sig)+b'\n'+body
(root/'expired').write_bytes(bad)
reject(verify,bad,key,31)
dest=root/'verified'
stage(io.BytesIO(b'fixture'),verify(feed,key,31)[2][0],dest)
reject(stage,io.BytesIO(b'altered'),verify(feed,key,31)[2][0],dest)
assert dest.read_bytes()==b'fixture'
print('Desktop signed fixture, expiry, corruption, rollback and staging passed')
