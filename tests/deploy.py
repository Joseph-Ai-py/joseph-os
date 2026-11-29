"""Static URL resolution, not HTTP testing."""
import os,json,subprocess,hashlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote,parse_qs
root=Path(__file__).resolve().parents[1];dist=root/'dist'
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  for k in ['href','src']:
   if k in d:self.links.append((tag,d[k]))
for base in ['/','/joseph-os/','/custom/project/']:
 subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':base},check=True,stdout=subprocess.DEVNULL)
 info=json.loads((dist/'build-info.json').read_text());assert info['basePath']==base
 catalog=json.loads((root/'src/data/repositories.json').read_text());assert info['repositoryCount']==len(catalog['repositories'])
 assert (dist/'.nojekyll').is_file() and 'Cache-Control: no-store' in (dist/'_headers').read_text()
 count=0; hashes=0
 for f in dist.rglob('*.html'):
  rel=f.relative_to(dist).as_posix();url='https://example.test'+base+rel.removesuffix('index.html');p=Links();p.feed(f.read_text())
  if rel=='404.html':url='https://example.test'+base+'does/not/exist/'
  for tag,link in p.links:
   if link.startswith('#') or not link:continue
   resolved=urlsplit(urljoin(url,link));
   if resolved.netloc!='example.test':continue
   assert resolved.path.startswith(base),(base,rel,link,resolved.path)
   target=dist/unquote(resolved.path[len(base):]);target=target/'index.html' if target.is_dir() else target
   assert target.is_file(),(rel,link,target)
   if tag in ('script','link') and target.suffix in ('.js','.css','.svg'):
    assert parse_qs(resolved.query).get('v')==[hashlib.sha256(target.read_bytes()).hexdigest()[:12]],(rel,link);hashes+=1
   count+=1
 assert hashes>0
 for repo in catalog['repositories']:
  assert repo['visibility']=='public';assert json.loads((dist/'repositories'/ (repo['name']+'.repo.json')).read_text())==repo
 assert len(list((dist/'repositories').glob('*.repo.json')))==len(catalog['repositories'])
 print(f'PASS {base}: {count} internal URL references, {hashes} asset fingerprints, nested 404 home, {len(catalog["repositories"])} public metadata files')
subprocess.run(['node','src/build.mjs'],cwd=root,env={**os.environ,'SITE_BASE_PATH':'/'},check=True,stdout=subprocess.DEVNULL)
