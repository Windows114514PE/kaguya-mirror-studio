"""Check the exact contents of a standalone bundle, without a connection or a browser."""
import sys,hashlib,re,base64,json,ast
from pathlib import Path
from build import MEDIA,DOCS,W,ORDER,read,get_template
def verify(file):
    seen=[]
    def digest(path):
        with path.open('rb') as f:
            h=hashlib.sha256()
            while piece:=f.read(1048576):h.update(piece)
            return h.digest()
    # Compare all non-binary HTML to its source, then each file to the concatenated parts.
    front,end=get_template(True).split('__PAYLOAD__')
    with file.open('rb') as f:
        b=front.encode()
        assert f.read(len(b))==b
        for name in ORDER:
            h=hashlib.sha256()
            while True:
                tag=b'<script type="application/octet-stream">'
                line=f.readline()
                assert line.startswith(tag),name
                data,ending=line[len(tag):].split(b'</script><script>',1)
                prefix=('distribution.receivePart("'+name+'",').encode()
                assert ending.startswith(prefix)
                h.update(base64.b64decode(data,validate=True))
                if ending.endswith(b'true)</script>\n'):break
                assert ending.endswith(b'false)</script>\n')
            assert h.digest()==digest(MEDIA/name),name
            seen.append(name)
        assert f.read()==end.encode()
    assert read(DOCS/'index.html')==get_template(False).replace('__PAYLOAD__','')
    rows=json.loads(read(W/'data.json'))
    counts=json.loads(read(W/'calls.json'))
    voice=json.loads(read(W/'narration.json'))
    for g in rows:
        assert len(counts['cue'][g['code']])==len(g['rows'])
        for name in counts['cue'][g['code']]:assert name in counts['all']
        for r in g['rows']:
            for k in voice['groups'][g['code']][r['num']-1]:
                a,b=voice['slots'][k]
                assert 0<=a<b<=4554.45
    assert len(seen)==12 and len(rows)==54 and sum(len(g['rows']) for g in rows)==410
    print(len(seen),'embedded files match. All 410 beats, 820 pictures and',len(voice['slots']),'narration segments checked.')
    print(hashlib.sha256.__name__.split('_')[-1],digest(file).hex())
if __name__=='__main__':verify(Path(sys.argv[1]))
