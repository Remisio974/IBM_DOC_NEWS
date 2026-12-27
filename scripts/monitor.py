#!/usr/bin/env python3
"""Daily source monitoring. Candidates are review-only; index and entries are untouched."""
import hashlib, json, re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES=[
    "https://www.ibm.com/support/pages/rpg-cafe",
    "https://www.ibm.com/support/pages/db2-i-technology-updates",
    "https://www.ibm.com/support/pages/db2-i-functional-enhancements",
    "https://www.ibm.com/docs/en/i",
]
def official(url):
    u=urllib.parse.urlparse(url)
    return u.scheme=="https" and u.hostname and (u.hostname=="ibm.com" or u.hostname.endswith(".ibm.com")) and not u.username and not u.password and not u.port
def normalize(s):return re.sub(r"\s+"," ",s).strip()
class Content(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True); self.base=base; self.skip=[]; self.text=[];self.links={};self.current=None
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","nav","footer","header","noscript"}:self.skip.append(tag)
        if self.skip:return
        if tag=="a":
            href=dict(attrs).get("href",""); url=urllib.parse.urljoin(self.base,href).split("#")[0]
            if official(url) and ("/support/pages/" in url or "/docs/en/" in url):self.current=[url,[]]
    def handle_endtag(self,tag):
        if self.skip:
            if tag==self.skip[-1]:self.skip.pop()
            return
        if tag=="a" and self.current:
            url,parts=self.current;title=normalize(" ".join(parts))
            if title and len(title)<=250:self.links[url]=title
            self.current=None
    def handle_data(self,data):
        if self.skip:return
        t=normalize(data)
        if t:
            self.text.append(t)
            if self.current:self.current[1].append(t)
class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not official(newurl):raise ValueError("Redirection hors IBM")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url):
    opener=urllib.request.build_opener(OfficialRedirect)
    request=urllib.request.Request(url,headers={"User-Agent":"IBM-DOC-NEWS-monitor/1.7","Accept":"text/html"})
    with opener.open(request,timeout=25) as response:
        if not official(response.url):raise ValueError("Source invalide")
        data=response.read(3_000_001)
        if len(data)>3_000_000:raise ValueError("Source trop volumineuse")
        parser=Content(response.url);parser.feed(data.decode(response.headers.get_content_charset() or "utf-8","replace"))
    text=normalize(" ".join(parser.text))
    if len(text)<150:raise ValueError("Contenu absent")
    digest=hashlib.sha256(text.encode()).hexdigest()
    return {"digest":digest,"links":dict(sorted(parser.links.items()))}
def run(root=ROOT, get=fetch):
    statepath=root/"review/state.json"; candidatepath=root/"review/candidates.json"
    previous=json.loads(statepath.read_text()) if statepath.exists() else {}
    candidates=json.loads(candidatepath.read_text()) if candidatepath.exists() else []
    ids={c["id"] for c in candidates}; state=dict(previous);errors=0
    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    def add(source,url,title,kind,digest):
        key=hashlib.sha256((source+"\n"+url+"\n"+kind+"\n"+digest).encode()).hexdigest()[:24]
        if key in ids:return
        ids.add(key);candidates.append({"id":key,"status":"à vérifier","detectedAt":now,"source":source,"url":url,"sourceTitle":title,"kind":kind,
            "draft":{"title":"","summary":"","before":"","after":"","requirements":[],"versions":[],"category":""}})
    for source in SOURCES:
        try:new=get(source)
        except Exception as e:
            errors+=1;print(f"{source}: échec ({type(e).__name__})",file=sys.stderr);continue
        old=previous.get(source)
        if old is None:
            add(source,source,"Première lecture de la source","initial",new["digest"])
        elif new["digest"]!=old["digest"] or new["links"]!=old["links"]:
            for url,title in new["links"].items():
                if old["links"].get(url)!=title:
                    add(source,url,title,"lien nouveau ou modifié",hashlib.sha256(title.encode()).hexdigest())
            add(source,source,"Contenu de la source modifié","modification",new["digest"])
        state[source]=new
    for path, obj in ((statepath,state),(candidatepath,candidates)):
        path.parent.mkdir(exist_ok=True)
        data=json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
        if not path.exists() or path.read_text()!=data:path.write_text(data)
    if errors:print(f"{errors} sources non consultées ; leur dernier état est conservé",file=sys.stderr)
    print(f"{len(candidates)} candidats cumulés ; aucune fiche publiée automatiquement.")
    return errors
if __name__=="__main__":sys.exit(1 if run()==len(SOURCES) else 0)
