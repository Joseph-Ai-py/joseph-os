import fs from 'node:fs';import {createHash} from 'node:crypto';import path from 'node:path';import {fileURLToPath} from 'node:url';import {execFileSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),dist=path.join(root,'dist'),tmp=path.join(root,'.classic-build');
const baseRaw=process.env.SITE_BASE_PATH||'/';if(!/^\/(?:[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\/)*$/.test(baseRaw.endsWith('/')?baseRaw:baseRaw+'/'))throw Error('Invalid SITE_BASE_PATH');const base=baseRaw.endsWith('/')?baseRaw:baseRaw+'/';
fs.rmSync(tmp,{recursive:true,force:true});execFileSync(process.execPath,[path.join(root,'src/build-classic.mjs')],{stdio:'inherit'});fs.renameSync(dist,tmp);fs.mkdirSync(dist);fs.renameSync(tmp,path.join(dist,'professional'));
const classic=path.join(dist,'professional');for(const name of ['_headers','robots.txt'])fs.copyFileSync(path.join(classic,name),path.join(dist,name));
function walk(dir){for(const ent of fs.readdirSync(dir,{withFileTypes:true})){const f=path.join(dir,ent.name);if(ent.isDirectory())walk(f);else if(ent.name==='index.html'){const href=path.relative(path.dirname(f),dist).split(path.sep).join('/')+'/';fs.writeFileSync(f,fs.readFileSync(f,'utf8').replace('<div class="actions">',`<div class="actions"><a class="btn" href="${href}">Explore OS</a>`));}}}walk(classic);
fs.mkdirSync(path.join(dist,'os'));fs.cpSync(path.join(root,'src/os'),path.join(dist,'os'),{recursive:true});
const data=JSON.parse(fs.readFileSync(path.join(root,'src/data/content.json'),'utf8'));fs.writeFileSync(path.join(dist,'os/content.js'),'window.PORTFOLIO='+JSON.stringify(data).replace(/</g,'\\u003c')+';\n');
fs.copyFileSync(path.join(dist,'os/index.html'),path.join(dist,'index.html'));fs.unlinkSync(path.join(dist,'os/index.html'));
let nf=fs.readFileSync(path.join(root,'src/os/404.html'),'utf8');fs.writeFileSync(path.join(dist,'404.html'),nf.replace('href="/"',`href="${base}"`));fs.unlinkSync(path.join(dist,'os/404.html'));
console.log('JOSEPH OS + 19 professional pages + 404 built.');

const catalog=JSON.parse(fs.readFileSync(path.join(root,'src/data/repositories.json'),'utf8'));
if(catalog.owner!=='Joseph-Ai-py'||!Array.isArray(catalog.repositories))throw Error('Invalid catalog');const seen=new Set();const repoDir=path.join(dist,'repositories');fs.mkdirSync(repoDir);
for(const r of catalog.repositories){if(r.visibility!=='public'||!/^[A-Za-z0-9_.-]+$/.test(r.name)||r.name==='.'||r.name==='..'||r.url!==`https://github.com/${catalog.owner}/${r.name}`||seen.has(r.name.toLowerCase()))throw Error('Invalid public repository record');seen.add(r.name.toLowerCase());fs.writeFileSync(path.join(repoDir,r.name+'.repo.json'),JSON.stringify(r,null,2)+'\n');}
fs.writeFileSync(path.join(dist,'os/repositories.js'),'window.REPOSITORIES='+JSON.stringify(catalog).replace(/</g,'\\u003c')+';\n');
console.log(`${seen.size} public repository files built.`);

// Versioned asset URLs invalidate browser cache when bytes change. HTML and repository data revalidate.
function fingerprint(dir){for(const ent of fs.readdirSync(dir,{withFileTypes:true})){const f=path.join(dir,ent.name);if(ent.isDirectory())fingerprint(f);else if(ent.name.endsWith('.html')){const html=fs.readFileSync(f,'utf8').replace(/(<(?:script|link)\b[^>]*?\b(?:src|href)="?)([^"\s>]+\.(?:css|js|svg))(")/g,(all,before,url,after)=>{if(url.startsWith('/')||url.includes('://'))return all;const asset=path.resolve(path.dirname(f),url);if(!asset.startsWith(dist+path.sep)||!fs.existsSync(asset))throw Error('Invalid asset '+url);const hash=createHash('sha256').update(fs.readFileSync(asset)).digest('hex').slice(0,12);return before+url+'?v='+hash+after});fs.writeFileSync(f,html)}}}fingerprint(dist);
fs.writeFileSync(path.join(dist,'_headers'),`/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Cache-Control: no-cache\n/repositories/*\n  ! Cache-Control\n  Cache-Control: no-store\n/os/repositories.js\n  ! Cache-Control\n  Cache-Control: no-cache\n`);
fs.writeFileSync(path.join(dist,'.nojekyll'),'');
fs.writeFileSync(path.join(dist,'build-info.json'),JSON.stringify({version:'2.2.0',basePath:base,repositoryCount:seen.size,snapshot:catalog.snapshot},null,2)+'\n');
console.log(`Deployment base: ${base}; asset fingerprints and cache rules applied.`);
