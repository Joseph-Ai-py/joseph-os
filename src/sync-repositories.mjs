import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
export const owner='Joseph-Ai-py';
export const target=new URL('./data/repositories.json',import.meta.url);
const validName=s=>typeof s==='string'&&/^[A-Za-z0-9_.-]+$/.test(s)&&s!=='.'&&s!=='..';
export async function fetchCatalog({fetcher=fetch,now=new Date(),token=process.env.GITHUB_TOKEN}={}){
 const repositories=[],seen=new Set();
 for(let page=1;page<=100;page++){
  const response=await fetcher(`https://api.github.com/users/${owner}/repos?type=owner&per_page=100&page=${page}`,{headers:{Accept:'application/vnd.github+json','User-Agent':'Joseph-OS-repository-sync','X-GitHub-Api-Version':'2022-11-28',...(token?{Authorization:`Bearer ${token}`}:{})},signal:AbortSignal.timeout(15000)});
  if(!response.ok)throw Error(`GitHub HTTP ${response.status}`);
  const batch=await response.json();if(!Array.isArray(batch)||batch.length>100)throw Error('Invalid GitHub response');
  for(const r of batch){
   if(!r||typeof r.private!=='boolean'||typeof r.visibility!=='string'||!r.owner?.login)throw Error('Invalid repository metadata');
   if(r.private!==false||r.visibility!=='public'||r.owner.login.toLowerCase()!==owner.toLowerCase())continue;
   if(!validName(r.name)||r.html_url!==`https://github.com/${owner}/${r.name}`||typeof r.default_branch!=='string'||typeof r.archived!=='boolean'||seen.has(r.name.toLowerCase()))throw Error('Invalid or duplicated public repository record');
   seen.add(r.name.toLowerCase());repositories.push({name:r.name,url:r.html_url,branch:r.default_branch,archived:r.archived,visibility:'public',language:typeof r.language==='string'?r.language:null,pushedAt:typeof r.pushed_at==='string'&&!Number.isNaN(Date.parse(r.pushed_at))?r.pushed_at:null});
  }
  if(batch.length<100)return {owner,snapshot:now.toISOString().slice(0,10),repositories:repositories.sort((a,b)=>a.name.localeCompare(b.name))};
 }
 throw Error('Pagination limit reached; incomplete list rejected');
}
export async function sync({file=target,fallback=false,fetcher=fetch,now=new Date(),token=process.env.GITHUB_TOKEN}={}){
 try{const catalog=await fetchCatalog({fetcher,now,token});const temp=new URL(file.href+'.tmp');try{fs.writeFileSync(temp,JSON.stringify(catalog,null,2)+'\n');fs.renameSync(temp,file)}finally{fs.rmSync(temp,{force:true})}return {status:'updated',count:catalog.repositories.length};}
 catch(error){if(!fallback||!fs.existsSync(file))throw error;const old=JSON.parse(fs.readFileSync(file,'utf8'));if(old.owner!==owner||!Array.isArray(old.repositories))throw error;console.warn(`::warning::Repository sync unavailable (${error.message}); last saved snapshot retained.`);return {status:'fallback',count:old.repositories.length};}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const r=await sync({fallback:process.argv.includes('--fallback')});console.log(`${r.status}: ${r.count} public repositories`)}catch(e){console.error(e.message);process.exitCode=1}}
