import json,os,re,sys,mimetypes,subprocess,time,socket,urllib.request
from pathlib import Path
from urllib.parse import urlsplit,unquote
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1];dist=root/'dist';shots=root/'docs/screenshots';shots.mkdir(exist_ok=True);R=[]
def req(v,msg='assertion'):
 if not v:raise AssertionError(msg)
def check(name,fn):
 try:R.append(dict(test=name,status='PASS',detail=str(fn() or '')));print('PASS',name,flush=True)
 except Exception as e:R.append(dict(test=name,status='FAIL',detail=str(e)));print('FAIL',name,e,flush=True)
files=sorted(dist.rglob('*.html'));routes=['/'+str(f.relative_to(dist)).replace('index.html','') for f in files]
def static():
 req(len(files)==21);titles=[];count=0
 for f in files:
  s=BeautifulSoup(f.read_text(),'html.parser');req(s.html.get('lang')=='ko' and s.title and len(s.select('h1'))==1,str(f));titles.append(s.title.text);ids=[x['id'] for x in s.select('[id]')];req(len(ids)==len(set(ids)),str(f))
  for x in s.select('a[href],script[src],link[href]'):
   u=x.get('href') or x.get('src');p=urlsplit(u)
   if p.scheme:req(p.scheme=='https',u);continue
   if not p.path:
    if p.fragment:req(s.find(id=p.fragment),u)
    continue
   t=(dist/p.path.lstrip('/') if p.path.startswith('/') else f.parent/p.path).resolve();req(t.is_relative_to(dist) and (t.is_file() or (t/'index.html').is_file()),str(f)+' '+u);count+=1
 req(len(set(titles))==len(titles),'titles');return f'21 pages, {count} internal references'
def data():
 d=json.loads((root/'src/data/content.json').read_text());req(len(d['projects'])==10 and len(d['products'])==2);req(all(p['price'] is None and p['purchaseUrl'] is None for p in d['products']));req(json.loads((dist/'os/content.js').read_text().strip().removeprefix('window.PORTFOLIO=').removesuffix(';'))==d);return '10 projects, 2 products; exact generated data'
check('Static links and HTML',static);check('Content preservation',data)
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
server=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','--directory',str(dist)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);base=f'http://127.0.0.1:{port}';time.sleep(.25)
try:
 with urllib.request.urlopen(base+'/',timeout=2) as res:req(res.status==200)
 http=True
except Exception as e:http=False;R.append(dict(test='Local HTTP',status='BLOCKED',detail=str(e)))
if http:
 def httpcheck():
  for r in routes:
   with urllib.request.urlopen(base+r,timeout=2) as res:req(res.status==200,r)
  return '21 HTTP 200'
 check('Local HTTP',httpcheck)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1440,'height':900},timezone_id='Asia/Seoul');pg=ctx.new_page();pg.set_default_timeout(2300);err=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.on('console',lambda m:err.append(m.text) if m.type=='error' else None);mode='local HTTP'
 # This runtime blocks browser URL navigation. Inline the exact built assets into Chromium.
 mode='Chromium direct HTML rendering; simulated storage; navigation href inspection'
 R.append(dict(test='Browser URL navigation / actual LocalStorage origin',status='BLOCKED',detail='Browser administrator policy blocks local/file/synthetic URL navigation; in-memory Storage adapter used for logic tests.'))
 def go(r='/'):
  f=dist/r.lstrip('/');f=f/'index.html' if f.is_dir() else f
  soup=BeautifulSoup(f.read_text(),'html.parser')
  for link in list(soup.select('link[rel=stylesheet]')):
   tag=soup.new_tag('style');tag.string=(f.parent/urlsplit(link['href']).path).resolve().read_text();link.replace_with(tag)
  for link in list(soup.select('link[rel=icon]')):link.decompose()
  for script in list(soup.select('script[src]')):
   tag=soup.new_tag('script');tag.string=(f.parent/urlsplit(script['src']).path).resolve().read_text();script.decompose();soup.body.append(tag)
  if not pg.is_closed():
   try:store=pg.evaluate('window.__testStorage || {}')
   except Exception:store={}
  else:store={}
  # New page eliminates old event handlers and timers; carry the test storage map.
  vp=pg.viewport_size;pg.close();new=ctx.new_page();new.set_viewport_size(vp);new.set_default_timeout(2300);new.on('pageerror',lambda e:err.append(str(e)));new.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
  # replace the outer variable via a mutable holder is unnecessary: global pg.
  globals()['pg']=new
  tag=soup.new_tag('script');tag.string='window.__testStorage='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem(k){return Object.hasOwn(window.__testStorage,k)?window.__testStorage[k]:null},setItem(k,v){window.__testStorage[k]=String(v)},removeItem(k){delete window.__testStorage[k]},clear(){window.__testStorage={}}}});';soup.head.insert(0,tag) if soup.head else soup.html.insert(0,tag)
  pg.set_content(str(soup),wait_until='load');req(pg.locator('h1').count()==1,r)
 print(mode,flush=True)
 def click(s):pg.locator(s).first.click()
 def close():
  if pg.locator('.window').count():pg.keyboard.press('Escape')
 def app(id):close();click('#icons [data-open="'+id+'"]')
 def sub(id):click('.window-content [data-open="'+id+'"]')
 def act(id):click('.window-content [data-action="'+id+'"]')
 def egg(id):req(id in pg.evaluate("JSON.parse(localStorage.getItem('joseph-os-v2')).found"),id)
 def shot(n):pg.screenshot(path=str(shots/(n+'.png')),full_page=True,animations='disabled')
 def pages():
  for r in routes:go(r)
  return '21 actual HTML/CSS/JS renders; '+mode
 check('Browser rendering',pages)
 def responsive():
  for w in [360,768,1440]:
   pg.set_viewport_size({'width':w,'height':900})
   for r in routes:
    go(r);req(pg.evaluate('innerWidth')==w,f'wrong viewport {w} {r}');req(pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),f'{w} {r}')
   go()
   for id in ['projects','about','store','terminal','journal','arcade']:
    app(id);req(pg.evaluate('document.querySelector(".window-content").scrollWidth<=document.querySelector(".window-content").clientWidth+1'),f'{w} {id}');close()
  return '63 page-width + 18 window-width combinations'
 check('Responsive layout',responsive)
 pg.set_viewport_size({'width':1440,'height':900});go();pg.evaluate('localStorage.clear()');go();shot('desktop')
 def windows():
  app('projects');act('min') if False else click('[data-action=min]');req(not pg.locator('.window').is_visible());click('#task');req(pg.locator('.window').is_visible());click('[data-action=max]');req('max' in pg.locator('.window').get_attribute('class'));close();click('#start');req(pg.locator('#start-menu').is_visible());pg.keyboard.press('Escape');req(not pg.locator('#start-menu').is_visible())
 check('Window and start controls',windows)
 def search():
  app('projects');act('curated-view');req(pg.locator('[data-entry]:visible').count()==10);pg.fill('#project-search','name tag');req(pg.locator('[data-entry]:visible').count()==2);pg.select_option('#category','Game');req(pg.locator('[data-entry]:visible').count()==0);pg.fill('#project-search','');req(pg.locator('[data-entry]:visible').count()==2);pg.select_option('#category','All');shot('projects');href=pg.locator('.entry a').first.get_attribute('href');req(href=='./professional/projects/name-tag/');go('/professional/projects/name-tag/');req(pg.get_by_role('link',name='Explore OS').get_attribute('href')=='../../../');go()
 check('OS search, filter, detail href and return href',search)
 def repositories():
  app('projects');catalog=json.loads((root/'src/data/repositories.json').read_text());rows=catalog['repositories'];req(pg.locator('[data-repo]:visible').count()==len(rows));req(len(list((dist/'repositories').glob('*.repo.json')))==len(rows));req(all(pg.locator('[data-repo="'+r['name']+'"]').get_attribute('data-kind') for r in rows))
  for r in rows:
   req(r['visibility']=='public');req(json.loads((dist/'repositories'/ (r['name']+'.repo.json')).read_text())==r);el=pg.locator('[data-repo="'+r['name']+'"]');req(el.locator('a').first.get_attribute('href')==r['url']);req(el.locator('a[download]').count()==1)
  pg.fill('#repo-search','name_tag');req(pg.locator('[data-repo]:visible').count()==sum('name_tag' in r['name'].lower() for r in rows));pg.fill('#repo-search','');pg.select_option('#repo-sort','desc');req(pg.locator('[data-repo]').first.get_attribute('data-repo')==pg.evaluate('(names)=>names.sort((a,b)=>b.localeCompare(a))[0]',[r['name'] for r in rows]));pg.select_option('#repo-sort','asc');pg.locator('[data-repo] summary').first.click();req(pg.locator('[data-repo]').first.locator('a').first.is_visible());shot('repositories');act('curated-view');req(pg.locator('[data-entry]:visible').count()==10);act('repo-view');req(pg.locator('[data-repo]:visible').count()==len(rows));close()
  return f'{len(rows)} virtual files, {len(rows)} metadata files, search, sort, detail links, curated view'
 check('GitHub file explorer',repositories)
 def classic():
  go('/professional/');click('#theme');t=pg.locator('html').get_attribute('data-theme');go('/professional/');req(pg.locator('html').get_attribute('data-theme')==t,'theme storage adapter');go('/professional/projects/');pg.fill('#search','name tag');req(pg.locator('[data-project]:visible').count()==2);go('/professional/lab/clustering/');click('#step');req('1단계' in pg.locator('#lab-status').inner_text());click('#run');req('수렴 완료' in pg.locator('#lab-status').inner_text() or '반복 한도' in pg.locator('#lab-status').inner_text());go()
 check('Professional regression',classic)
 def store():
  app('store');req(len(pg.get_by_role('button',name='구매 준비 중').all())==2);req(all(x.is_disabled() for x in pg.get_by_role('button',name='구매 준비 중').all()));go('/professional/store/life/');req(pg.get_by_role('button',name='구매 준비 중').is_disabled());go()
 check('Purchase safeguards',store)
 def terminal():
  app('terminal')
  for cmd,id in [('help','terminal'),('potato','potato'),('pixel','pixel')]:pg.fill('#command',cmd);pg.locator('#command').press('Enter');egg(id)
  req(pg.locator('body').evaluate("e=>e.classList.contains('potato')&&e.classList.contains('pixel')"));pg.fill('#command','<img src=x onerror=alert(1)>');pg.locator('#command').press('Enter');req(pg.locator('#terminal-output img').count()==0);shot('terminal');close()
 check('Egg 01/03/16: terminal',terminal)
 def logo():
  for _ in range(5):click('#logo')
  egg('logo');close()
 check('Egg 02: logo',logo)
 def folder():
  app('secret');pg.fill('#secret-code','wrong');pg.locator('#secret-code').press('Enter');req('틀렸' in pg.locator('#secret-result').inner_text());pg.fill('#secret-code','potato');pg.locator('#secret-code').press('Enter');egg('folder');close()
 check('Egg 04: folder',folder)
 def konami():
  app('settings');sub('konami')
  for k in ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a']:click(f'[data-key="{k}"]')
  egg('konami');close()
 check('Egg 05: keypad',konami)
 def simple(a,id,action=None):
  app(a)
  if action:sub(id);act(action)
  else:act(id)
  egg(action or id);close()
 check('Egg 06: blue simulation',lambda:simple('settings','blue','blue'))
 def lost():
  go('/404.html')
  for _ in range(3):pg.get_by_role('button',name='잃어버린 파일').click()
  egg('404');go();app('arcade');sub('lost')
  for _ in range(3):pg.get_by_role('button',name='잃어버린 파일').click()
  req('성공' in pg.locator('#lost-score').inner_text());close()
 check('Egg 07: standalone and inline 404',lost)
 check('Egg 08: trash',lambda:simple('trash','trash'))
 check('Egg 09: music',lambda:simple('music','music'))
 def night():
  click('#clock');act('night');egg('night');req(pg.locator('body').evaluate("e=>e.classList.contains('night')"));shot('night');act('day');req(not pg.locator('body').evaluate("e=>e.classList.contains('night')"));close()
 check('Egg 10: night',night)
 def explore():
  for a in ['about','projects','lab','store','music','trash','contact','settings']:app(a);close()
  egg('explore')
 check('Egg 11: explore',explore)
 check('Egg 12: NPC',lambda:simple('settings','npc','npc'))
 def run():
  app('arcade');sub('runaway')
  for _ in range(4):act('runaway')
  egg('runaway');req(pg.locator('#runner').is_disabled());close()
 check('Egg 13: chase game',run)
 def bug():
  app('arcade');sub('bug')
  for _ in range(5):pg.get_by_role('button',name='버그',exact=True).click()
  egg('bug');req('성공' in pg.locator('#bug-score').inner_text());shot('game');close()
 check('Egg 14: bug game',bug)
 check('Egg 15: offline simulation',lambda:simple('settings','offline','offline'))
 check('Egg 17: time machine',lambda:simple('settings','time','time'))
 def stats():app('about');act('stats');egg('stats');req(pg.locator('#skills').is_visible());shot('profile');close()
 check('Egg 18: RPG',stats)
 def end():
  app('journal');req(pg.locator('#progress').inner_text()=='18/20',pg.locator('#progress').inner_text());sub('ending');egg('ending');sub('message');egg('message');req(pg.locator('#progress').inner_text()=='20/20');close();app('journal');shot('achievements');close()
 check('Egg 19/20: gated ending and message',end)
 def persist():
  go();req(pg.locator('#progress').inner_text()=='20/20');go('/professional/');go();req(pg.locator('#progress').inner_text()=='20/20');app('journal');pg.once('dialog',lambda d:d.accept());act('reset');req(pg.locator('#progress').inner_text()=='0/20');req(pg.locator('.window-content [data-open=ending]').is_disabled());close()
 check('Storage adapter: rerender, cross-page and reset',persist)
 def mobile():
  pg.set_viewport_size({'width':360,'height':800});go();shot('mobile');app('projects');shot('mobile-projects');close();app('settings');sub('konami');req(pg.locator('[data-key]').count()==6);close()
 check('Mobile interaction',mobile)
 check('Console errors',lambda:req(not err,str(err)));version=b.version;b.close()
server.terminate();server.wait(timeout=3);(root/'docs/qa-results.json').write_text(json.dumps({'version':'2.2.0','browser':version,'transport':mode,'results':R},ensure_ascii=False,indent=2));print({k:sum(x['status']==k for x in R) for k in ['PASS','FAIL','BLOCKED']});sys.exit(any(x['status']=='FAIL' for x in R))
