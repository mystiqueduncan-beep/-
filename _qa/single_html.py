"""Bundle only the four teacher-requested works into their canonical HTML files.
Shared assets remain editable; marked elements are reproducibly generated. No bundler
or runtime installation is needed to open the published HTML.
"""
import argparse, base64, hashlib, re
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
PAGES=("trend.html","calculator.html","dashboard.html","pitch.html")
BLOCK=re.compile(r'<(?P<t>style|script)\b[^>]*\sdata-single-tag="(?P<o>[A-Za-z0-9+/=]*)"[^>]*>.*?</(?P=t)>|<(?:link|meta)\b[^>]*\sdata-single-tag="(?P<v>[A-Za-z0-9+/=]*)"[^>]*>',re.S|re.I)
ASSETS=re.compile(r'<link\b[^>]*>|<script\b[^>]*>\s*</script>',re.S|re.I)
CSP=re.compile(r'<meta\b[^>]*http-equiv="Content-Security-Policy"[^>]*>',re.I)
OFFLINE="""(() => {
 if (location.protocol !== "file:") return;
 document.addEventListener("click", event => {
   const link=event.target.closest?.("a[href]");
   if (!link) return;
   if (link.hasAttribute("data-pitch-pdf")) {
     const pdf=link.getAttribute("href");
     if (pdf.startsWith("assets/pitch-")) link.href="https://mystiqueduncan-beep.github.io/-/"+pdf;
     return;
   }
   const href=link.getAttribute("href"), match=/^(index|contact|trend|calculator|dashboard|pitch|data-visualization)\\.html(#[^\\s]*)?$/.exec(href);
   if (!match) return;
   if (match[1]+".html" === location.pathname.split("/").pop()) {
     if (match[2]) link.setAttribute("href",match[2]);
     else link.setAttribute("href","#top");
   } else link.href="https://mystiqueduncan-beep.github.io/-/"+href;
 },true);
})();"""
def mark(tag):
 return base64.b64encode(tag.encode()).decode()
def unbundle(source):
 return BLOCK.sub(lambda m:base64.b64decode(m["o"] if m["o"] is not None else m["v"]).decode(),source)
def sha(script):
 return "'sha256-"+base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()+"'"
def bundle(source):
 hashes=[]
 def asset(m):
  tag=m[0]
  u=re.search(r'\b(?:src|href)="([^"]+)"',tag)
  if not u:return tag
  url=u[1]; path=urlsplit(url)
  if path.scheme or path.netloc:return tag
  name=path.path
  if tag.startswith("<link") and 'rel="stylesheet"' in tag:
   content=(ROOT/name).read_text()
   assert not re.search(r'@import|url\(\s*["\']?(?!data:|https:|#)[^)]',content),name+" requires URL rewriting"
   assert not re.search(r'</style',content,re.I)
   media=re.search(r'\bmedia="([^"]+)"',tag)
   return f'<style data-single-tag="{mark(tag)}" data-source="{url}"'+(f' media="{media[1]}"' if media else '')+'>'+content+'</style>'
  if tag.startswith("<link") and 'rel="icon"' in tag:
   mime='image/svg+xml' if name.endswith('.svg') else ('image/png' if name.endswith('.png') else 'image/x-icon')
   raw=base64.b64encode((ROOT/name).read_bytes()).decode()
   sizes=re.search(r'\bsizes="([^"]+)"',tag)
   size_attr=f' sizes="{sizes[1]}"' if sizes else ''
   return f'<link rel="icon" type="{mime}" href="data:{mime};base64,{raw}"{size_attr} data-single-tag="{mark(tag)}">'
  if tag.startswith("<script") and name.endswith('.js'):
   assert 'defer' in tag and 'async' not in tag,tag
   code=(ROOT/name).read_text()
   assert not re.search(r'</script',code,re.I)
   # Inline classic scripts ignore defer. Register in original parser order
   # and run after body parsing, when their former deferred versions ran.
   code='document.addEventListener("DOMContentLoaded", () => {\n'+code+'\n}, {once:true});'
   hashes.append(sha(code))
   return f'<script data-single-tag="{mark(tag)}" data-source="{url}">'+code+'</script>'
  return tag
 result=ASSETS.sub(asset,source)
 script='<script data-single-tag="">'+OFFLINE+'</script>'
 assert result.count('</body>')==1
 result=result.replace('</body>',script+'</body>',1)
 hashes.append(sha(OFFLINE))
 def policy(m):
  original=m[0]
  assert "script-src 'self'" in original
  return original.replace("script-src 'self'","script-src 'self' "+" ".join(hashes),1)[:-1]+f' data-single-tag="{mark(original)}">'
 result=CSP.sub(policy,result)
 assert unbundle(result)==source
 return result

def verify():
 for name in PAGES:
  path=ROOT/name; raw=path.read_text()
  assert raw==bundle(unbundle(raw)),name+": generated CSS/JS/links/CSP are stale; run python3 _qa/single_html.py"
  print(name+": self-contained local CSS/JS and preserved template")
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
 if args.check:verify()
 else:
  for name in PAGES:
   path=ROOT/name;path.write_text(bundle(unbundle(path.read_text())))
  verify()
