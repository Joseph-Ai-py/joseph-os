"""Real HTTP/browser smoke tests for an ordinary network-enabled development/CI runner."""
import json, base64, functools, http.server, os, shutil, subprocess, tempfile, threading, urllib.request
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
     page.goto(url+'os/admin/');page.wait_for_function("document.querySelector('#status').textContent.includes('로드 완료')")
     original=json.loads((root/'src/data/content.json').read_text())
     writes=[]
     def github_mock(route):
      request=route.request
      if request.method=='OPTIONS':
       return route.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-methods':'GET, PUT, OPTIONS','access-control-allow-headers':'*'})
      if request.url.endswith('/user'):payload={'login':'Joseph-Ai-py'}
      elif request.method=='PUT':
       body=request.post_data_json;writes.append(json.loads(base64.b64decode(body['content'])));assert body['sha']=='mock-original';payload={'content':{'sha':'mock-updated'},'commit':{'sha':'mock-commit'}}
      else:payload={'sha':'mock-original','content':base64.b64encode(json.dumps(original).encode()).decode()}
      route.fulfill(status=200,json=payload,headers={'access-control-allow-origin':'*'})
     page.route('https://api.github.com/**',github_mock)
     page.fill('#token','test-only-token');page.click('#connect');page.wait_for_function("document.querySelector('#status').textContent.includes('연결 완료')")
     page.fill('#field-id','qa-page');page.fill('#field-title','QA 페이지');page.fill('#field-description','테스트 요약');page.fill('#field-body','테스트 본문');page.click('#save')
     page.fill('#field-title','수정된 QA 페이지');page.click('#save');assert page.locator('#preview').inner_text().startswith('수정된 QA 페이지')
     page.once('dialog',lambda d:d.accept());page.click('#publish');page.wait_for_function("document.querySelector('#status').textContent.includes('커밋 성공')");assert writes[-1]['pages'][-1]['title']=='수정된 QA 페이지'
     page.once('dialog',lambda d:d.accept());page.click('#remove');assert page.locator('#items').get_by_text('수정된 QA 페이지').count()==0
     page.click('#disconnect');assert page.locator('#publish').is_disabled();assert page.locator('#token').input_value()=='';page.unroute('https://api.github.com/**',github_mock);page.on('dialog',lambda d:d.accept())
     print('PASS Content Studio mock GitHub connect, create, edit, publish, delete draft, disconnect')
     response=page.goto(url+'absent/nested/page/');assert response.status==404
     for _ in range(3):page.get_by_role('button',name='잃어버린 파일').click()
     page.get_by_role('link',name='작업실로 돌아가기').click();assert page.url.rstrip('/')==url.rstrip('/');assert '404' in page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found")
     ctx.close();ctx=p.chromium.launch_persistent_context(str(profile),**kwargs);page=ctx.pages[0];page.goto(url);found=page.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found");assert {'potato','404'}<=set(found);ctx.close()
    print('PASS real HTTP + navigation + nested 404 + persistent browser storage:',base)
   finally:server.shutdown();thread.join(timeout=3)
subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':'/'},check=True)
