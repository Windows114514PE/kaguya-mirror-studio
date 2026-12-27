"""Preview the static site with byte-range seeking. Binds to loopback only."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import os,re,sys,functools,mimetypes
DOCS=Path(__file__).resolve().parent.parent/'docs'
class RangeFiles(SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*args):pass
    def send_head(self):
        self.left=None
        path=Path(self.translate_path(self.path))
        if not path.resolve().is_relative_to(DOCS.resolve()):
            self.send_error(403);return None
        m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        if not m or not path.is_file():return super().send_head()
        size=path.stat().st_size
        low=int(m[1]);high=min(size-1,int(m[2]) if m[2] else size-1)
        if low>high:self.send_error(416);return None
        self.left=high-low+1
        self.send_response(206)
        self.send_header('Content-Type',self.guess_type(str(path)))
        self.send_header('Content-Range',f'bytes {low}-{high}/{size}')
        self.send_header('Content-Length',str(self.left))
        self.send_header('Accept-Ranges','bytes')
        self.end_headers()
        f=path.open('rb');f.seek(low);return f
    def copyfile(self,source,out):
        try:
            if self.left is None:return super().copyfile(source,out)
            while self.left:
                part=source.read(min(65536,self.left))
                if not part:break
                out.write(part);self.left-=len(part)
        except (ConnectionError, OSError):pass
    def handle(self):
        try:return super().handle()
        except ConnectionError:pass
if __name__=='__main__':
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8765
    endpoint=('127.0.0.1',port)
    with ThreadingHTTPServer(endpoint,functools.partial(RangeFiles,directory=str(DOCS))) as srv:
        print('http://%s:%s/'%srv.server_address,flush=True)
        srv.serve_forever()
