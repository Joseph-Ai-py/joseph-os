"""Real HTTP/browser smoke tests for an ordinary network-enabled development/CI runner."""
import functools, http.server, os, shutil, subprocess, tempfile, threading, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
for base in ['/', '/joseph-os/']:
 subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':base},check=True)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp); mount=tmp/'web'/base.strip('/');mount.mkdir(parents=True,exist_ok=True);shutil.copytree(root/'dist',mount,dirs_exist_ok=True)
  class Handler(http.server.SimpleHTTPRequestHandler):
   def send_error(self, code, message=None, explain=None):
    if code!=404:return super().send_error(code,message,explain)
    payload=(mount/'404.html').read_bytes();self.send_response(404);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload)
  with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(tmp/'web'))) as server:
   thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'+base
   try:
    with urllib.request.urlopen(url,timeout=5) as res:assert res.status==200
    with sync_playwright() as p:
     kwargs={'headless':True};exe=os.getenv('CHROMIUM_PATH');
     if exe:kwargs['executable_path']=exe
     profile=tmp/'browser'
     ctx=p.chromium.launch_persistent_context(str(profile),**kwargs);page=ctx.pages[0];page.set_default_timeout(10000)
     page.goto(url);page.locator('#icons [data-open="terminal"]').click();page.fill('#command','potato');page.locator('#command').press('Enter');assert 'potato' in page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found")
     page.reload();assert page.locator('#progress').inner_text().startswith('1/') or 'potato' in page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found")
     page.locator('a.plain').click();assert page.url.rstrip('/')==url.rstrip('/')+'/professional';page.get_by_role('link',name='Explore OS').click();assert page.url.rstrip('/')==url.rstrip('/')
     response=page.goto(url+'absent/nested/page/');assert response.status==404
     for _ in range(3):page.get_by_role('button',name='잃어버린 파일').click()
     page.get_by_role('link',name='작업실로 돌아가기').click();assert page.url.rstrip('/')==url.rstrip('/');assert '404' in page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found")
     ctx.close();ctx=p.chromium.launch_persistent_context(str(profile),**kwargs);page=ctx.pages[0];page.goto(url);found=page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found");assert {'potato','404'}<=set(found);ctx.close()
    print('PASS real HTTP + navigation + nested 404 + persistent browser storage:',base)
   finally:server.shutdown();thread.join(timeout=3)
subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':'/'},check=True)
