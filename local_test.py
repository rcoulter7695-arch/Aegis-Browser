import sys,ipaddress,subprocess,tempfile,pathlib
sys.path[:0]=['desktop','AppDir/usr/app']
import segno,nearby,vault
nearby.NETS.append(ipaddress.ip_network('127.0.0.0/8'))
state={'zoom':'120','newtab':'true','link:https://desktop.example':'Desktop'}
def apply(host,local,base):
    global state
    state=vault.combine(local,base,state)
    return state
with tempfile.TemporaryDirectory() as folder:
    code=nearby.make_code('192.168.0.5')
    path=pathlib.Path(folder)/'trial.png'
    segno.make(code,micro=False,error='m').save(str(path),scale=5,border=4)
    local=code.replace('192.168.0.5','127.0.0.1')
    host=nearby.Host(local,apply)
    try:
        subprocess.run(['java','-cp','json.jar:zxing.jar:javacheck','org.aegis.preview.LocalInterop',str(path)],check=True)
        assert state=={'zoom':'120','newtab':'true','images':'false','link:https://mobile.example':'Renamed'}
        before=state.copy()
        try:nearby.exchange(nearby.make_code('127.0.0.1'),{'link:https://wrong.example':'No'},None)
        except ConnectionError:pass
        else:raise AssertionError('wrong key')
        assert state==before
        assert nearby.exchange(local,{},None)==before
        assert not nearby.private('8.8.8.8')
        print('Incorrect key rejected, no mutations, desktop sync passed')
    finally:host.close()
