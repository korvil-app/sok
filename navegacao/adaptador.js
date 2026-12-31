// Adaptador original KORVIL — sok/navegacao (v2 frente1, offline principal)
// Base servidor/PC: Playwright (Apache-2.0). Biblioteca nao copiada.
export function status(){ return {ia:'sok',funcao:'navegacao',offlinePrincipal:true,
  exigeDownload:'Playwright: servidor/PC com Node + npm install playwright + baixar navegador (centenas de MB) na 1a vez.',
  semDownload:'analisarHTML/normalizarUrl/fila executam; automacao nao finge funcionar.'}; }
export async function carregar(){ return {ok:false,fallback:'analisarHTML',
  motivo:'Playwright nao carrega dentro da pagina; roda em servidor/PC (ver README)'}; }
export function normalizarUrl(url,base){ try{ return new URL(url,base||undefined).href; }
  catch(e){ return null; } }
const limpa = s => String(s||'').replace(/<script[\s\S]*?<\/script>/gi,' ')
  .replace(/<style[\s\S]*?<\/style>/gi,' ').replace(/<[^>]+>/g,' ')
  .replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim();
export function analisarHTML(html,urlBase=''){ const fonte=String(html||'');
  const titulo=limpa((fonte.match(/<title[^>]*>([\s\S]*?)<\/title>/i)||[])[1]||'');
  const links=[...fonte.matchAll(/<a\b[^>]*href\s*=\s*["']([^"']+)["'][^>]*>([\s\S]*?)<\/a>/gi)]
    .map(m=>({url:normalizarUrl(m[1],urlBase||undefined),texto:limpa(m[2])})).filter(l=>l.url);
  return {titulo,links,texto:limpa(fonte).slice(0,5000)}; }
export function criarFila(urls=[]){ const fila=[...new Set(urls.map(u=>normalizarUrl(u)).filter(Boolean))];
  return {fila,proxima:()=>fila.shift()||null,restantes:()=>fila.length,
    adicionar:u=>{ const n=normalizarUrl(u); if(n&&!fila.includes(n)) fila.push(n); return fila.length; }}; }
export function abrir(url){ const n=normalizarUrl(url); if(!n) return {ok:false,motivo:'URL invalida'};
  if(!globalThis.open) return {ok:false,motivo:'sem navegador neste ambiente',url:n};
  globalThis.open(n,'_blank','noopener'); return {ok:true,url:n}; }
export function testeOffline(){ const r=analisarHTML(
    '<title> KORVIL </title><a href="/alfa">Alfa</a><a href="https://exemplo.com/x">X</a><p>ola mundo</p>',
    'https://korvil-app.github.io/');
  const f=criarFila(['https://exemplo.com/a','https://exemplo.com/a']);
  const ok=r.titulo==='KORVIL' && r.links.length===2
    && r.links[0].url==='https://korvil-app.github.io/alfa' && f.restantes()===1;
  return {ok,detalhe:{analise:r,fila:f.fila}}; }
