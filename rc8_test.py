import json,io
from unittest.mock import patch
from aegis import tracker,workspace_document,QUrl
import release_check as rc
assert tracker('news.example','px.clarity.ms')
assert tracker('news.example','doubleclick.net.')
assert not tracker('news.example','notclarity.ms')
assert not tracker('www.hotjar.com','cdn.hotjar.com')
assert not tracker('','fullstory.com')
for path in ['docs.google.com/spreadsheets/d/x','drive.google.com/file/d/x/view','docs.google.com/document/d/a','docs.google.com/presentation/d/x']:
    assert workspace_document(QUrl('https://'+path))
for path in ['http://docs.google.com/document/a','https://docs.google.com.example/document/a','https://drive.google.com:8443/file/d/a/view','https://docs.google.com/','https://x@docs.google.com/document/a']:
    assert not workspace_document(QUrl(path))
for tag,pre,expect in [('v1.0.0',False,-1),('v0.9.9',False,0),('v2.0.0',True,0),('v1.0.0/evil',False,0),('v1.0.1',False,-1)]:
    result=[]
    t=rc.Check()
    t.report.connect(lambda m,c:result.append(c))
    with patch('urllib.request.build_opener') as client:
        client.return_value.open.return_value=io.BytesIO(json.dumps(dict(tag_name=tag,draft=False,prerelease=pre)).encode())
        t.run()
        client.return_value.open.assert_called_once_with('https://api.github.com/repos/rcoulter7695-arch/Aevora-Browser/releases/latest',timeout=15)
    assert result==[expect],result
print('RC8 tracker, document and notification fixtures passed')
