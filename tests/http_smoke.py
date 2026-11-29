"""Local HTTP transport check, separate from browser and hosted platform tests."""
import functools,http.server,os,shutil,subprocess,tempfile,threading,urllib.request,urllib.error
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for base in ['/', '/joseph-os/']:
 subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':base},check=True,stdout=subprocess.DEVNULL)
 with tempfile.TemporaryDirectory() as tmp:
  web=Path(tmp);mount=web/base.strip('/');mount.mkdir(parents=True,exist_ok=True);shutil.copytree(root/'dist',mount,dirs_exist_ok=True)
  class Handler(http.server.SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
   def send_error(self,code,message=None,explain=None):
    if code!=404:return super().send_error(code,message,explain)
    data=(mount/'404.html').read_bytes();self.send_response(404);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
  with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(web))) as server:
   thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'+base
   try:
    files=[f for f in mount.rglob('*') if f.is_file() and not f.name.startswith('.') and f.name!='_headers']
    for f in files:
     rel=f.relative_to(mount).as_posix();route=rel.removesuffix('index.html')
     with urllib.request.urlopen(url+route,timeout=5) as res:assert res.status==200 and res.read()==f.read_bytes(),route
    try:urllib.request.urlopen(url+'absent/nested/page/',timeout=5);raise AssertionError('missing route should 404')
    except urllib.error.HTTPError as e:assert e.code==404 and f'href="{base}"'.encode() in e.read()
    print(f'PASS {base}: {len(files)} HTTP 200 and exact bytes; unknown nested path HTTP 404')
   finally:server.shutdown();thread.join(timeout=3)
subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':'/'},check=True,stdout=subprocess.DEVNULL)
