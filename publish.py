"""Run from the source root. Private key stays outside the checkout."""
import base64,hashlib,re,subprocess,sys,time
from pathlib import Path
def public(path):
    return base64.b64encode(subprocess.check_output(['openssl','pkey','-in',path,'-pubout','-outform','DER'])).decode()
def configure(repo,path):
    if not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+',repo):raise ValueError('Use OWNER/REPO')
    channel=repo+' '+public(path)+'\n'
    for folder in ('assets','desktop','win','AppDir/usr/app'):
        (Path(folder)/'channel.txt').write_text(channel)
def sign(path,directory,version,code):
    if not re.fullmatch(r'[0-9]{1,5}(\.[0-9]{1,5}){2}',version) or not 26<int(code)<2100000000:raise ValueError()
    root=Path(directory)
    if Path('desktop/channel.txt').read_text().split()[-1]!=public(path):raise ValueError('Public key mismatch')
    hashes=[]
    for suffix in ['x86_64.AppImage','Windows-x64.exe','Android.apk']:
        with (root/f'Aevora-{version}-{suffix}').open('rb') as f:
            hashes.append(hashlib.file_digest(f,'sha256').hexdigest())
    body=(' '.join(['aegis-v1',code,version,str(int(time.time())+30*86400),*hashes])+'\n').encode()
    sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',path],input=body)
    (root/'aegis.feed').write_bytes(base64.b64encode(sig)+b'\n'+body)
if __name__=='__main__':
    {'configure':configure,'sign':sign}[sys.argv[1]](*sys.argv[2:])
