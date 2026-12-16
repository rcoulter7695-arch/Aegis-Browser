import sys,os,tempfile,threading,ssl,subprocess,pathlib
sys.path[:0]=['desktop','cryptolinux','server']
import vault,server
with tempfile.TemporaryDirectory() as temp:
    root=pathlib.Path(temp)
    cert=str(root/'server.crt')
    key=str(root/'key')
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-days','1','-nodes','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost','-keyout',key,'-out',cert],check=True,stderr=subprocess.DEVNULL)
    db=root/'sync.db'
    invite=os.urandom(16).hex()
    srv=server.make_server(('127.0.0.1',0),db,invite)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert,key)
    srv.socket=ctx.wrap_socket(srv.socket,server_side=True)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    origin='https://localhost:'+str(srv.server_port)
    vault.certifi.where=lambda:cert
    session=vault.account(origin,'sample','unique example passphrase')
    one={'link:https://desktop.example':'Desktop','zoom':'120','newtab':'true','images':'true','ads':'true','home':'https://duckduckgo.com/'}
    try:vault.exchange(session,one,None,'bad')
    except vault.Problem:pass
    else:raise AssertionError('Invalid invite accepted')
    vault.exchange(session,one,None,invite)
    try:vault.exchange(session,one,None,invite)
    except vault.Conflict:pass
    else:raise AssertionError('duplicate account')
    wrong=vault.account(origin,'sample','other test passphrase')
    try:vault.request(wrong,'read')
    except vault.Problem:pass
    else:raise AssertionError('wrong password')
    assert b'desktop.example' not in db.read_bytes()
    trust=str(root/'trust')
    subprocess.run(['keytool','-importcert','-noprompt','-file',cert,'-keystore',trust,'-storepass','localtest'],check=True)
    subprocess.run(['java','-Djavax.net.ssl.trustStore='+trust,'-Djavax.net.ssl.trustStorePassword=localtest','-cp','json.jar:javacheck','org.aegis.preview.Interop',origin],check=True)
    changed=one.copy()
    changed['zoom']='150'
    final=vault.exchange(session,changed,one)
    assert final['zoom']=='150' and final['images']=='false' and final['newtab']=='true'
    assert 'link:https://desktop.example' not in final and final['link:https://mobile.example']=='Renamed'
    try:vault.request(session,'write',rev=1,blob=vault.encrypt(session[3],one))
    except vault.Conflict:pass
    else:raise AssertionError('stale write')
    assert vault.exchange(session,final,final)==final
    print('HTTPS registration, authentication, duplicate rejection, encrypted sync, deletes, conflict checks passed')
    srv.shutdown()
