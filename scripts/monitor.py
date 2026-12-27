#!/usr/bin/env python3
"""Daily source monitoring. Candidates are review-only; index and entries are untouched."""
import hashlib, json, re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VOLUBIS_INDEX="https://volubis.fr/pausecafe.html"
VOLUBIS_HOSTS={"volubis.fr","www.volubis.fr"}
ARCHIVE_LIMIT=6
ARCHIVE_PATTERN=re.compile(r"/Pausecaf/PAUSECAF(\d+)[a-z]*\.html?",re.I)
SOURCES=[
    "https://www.ibm.com/support/pages/rpg-cafe",
    "https://www.ibm.com/support/pages/db2-i-technology-updates",
    "https://www.ibm.com/support/pages/db2-i-functional-enhancements",
    "https://www.ibm.com/docs/en/i",
    VOLUBIS_INDEX,
]
def official(url):
    u=urllib.parse.urlparse(url)
    return u.scheme=="https" and u.hostname and (u.hostname=="ibm.com" or u.hostname.endswith(".ibm.com")) and not u.username and not u.password and not u.port
def volubis(url):
    u=urllib.parse.urlparse(url)
    return u.scheme=="https" and u.hostname in VOLUBIS_HOSTS and not u.username and not u.password and not u.port and not u.query and (u.path.lower()=="/pausecafe.html" or bool(ARCHIVE_PATTERN.fullmatch(u.path)))
def trusted(url):return official(url) or volubis(url)
def archive_url(url):
    u=urllib.parse.urlparse(url)
    if u.scheme=="http" and u.hostname in VOLUBIS_HOSTS:
        url=u._replace(scheme="https").geturl()
    if not volubis(url) or not ARCHIVE_PATTERN.fullmatch(u.path):return None
    return urllib.parse.urlparse(url)._replace(netloc="www.volubis.fr",fragment="").geturl()
def recent_archives(links):
    archives={a:title for url,title in links.items() if (a:=archive_url(url))}
    return sorted(archives,key=lambda url:(int(ARCHIVE_PATTERN.fullmatch(urllib.parse.urlparse(url).path).group(1)),url),reverse=True)[:ARCHIVE_LIMIT]
def normalize(s):return re.sub(r"\s+"," ",s).strip()
class Content(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True); self.base=base; self.skip=[]; self.text=[];self.links={};self.current=None
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","nav","footer","header","noscript"}:self.skip.append(tag)
        if self.skip:return
        if tag=="a":
            href=dict(attrs).get("href",""); url=urllib.parse.urljoin(self.base,href).split("#")[0]
            if volubis(self.base):
                url=archive_url(url)
                if url:self.current=[url,[]]
            elif official(url) and ("/support/pages/" in url or "/docs/en/" in url):self.current=[url,[]]
    def handle_endtag(self,tag):
        if self.skip:
            if tag==self.skip[-1]:self.skip.pop()
            return
        if tag=="a" and self.current:
            url,parts=self.current;title=normalize(" ".join(parts))
            if not title and volubis(url):title="Pause-café "+ARCHIVE_PATTERN.fullmatch(urllib.parse.urlparse(url).path).group(1)
            if title and len(title)<=250:self.links[url]=title
            self.current=None
    def handle_data(self,data):
        if self.skip:return
        t=normalize(data)
        if t:
            self.text.append(t)
            if self.current:self.current[1].append(t)
class TrustedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not trusted(newurl) or bool(volubis(req.full_url))!=bool(volubis(newurl)):raise ValueError("Redirection hors source autorisée")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url):
    if not trusted(url):raise ValueError("Source invalide")
    opener=urllib.request.build_opener(TrustedRedirect)
    request=urllib.request.Request(url,headers={"User-Agent":"IBM-DOC-NEWS-monitor/1.7","Accept":"text/html"})
    with opener.open(request,timeout=25) as response:
        if not trusted(response.url):raise ValueError("Source invalide")
        data=response.read(3_000_001)
        if len(data)>3_000_000:raise ValueError("Source trop volumineuse")
        encoding=response.headers.get_content_charset()
        if not encoding:
            meta=re.search(rb'charset\s*=\s*["\']?([a-zA-Z0-9_-]+)',data[:8192],re.I)
            encoding=meta.group(1).decode("ascii") if meta else None
        try:html=data.decode(encoding or "utf-8")
        except (UnicodeError,LookupError):html=data.decode("cp1252","replace")
        parser=Content(response.url);parser.feed(html)
    text=normalize(" ".join(parser.text))
    if len(text)<150:raise ValueError("Contenu absent")
    digest=hashlib.sha256(text.encode()).hexdigest()
    return {"digest":digest,"links":dict(sorted(parser.links.items()))}
def run(root=ROOT, get=fetch, *, require_success=False):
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
    def scan(source):
        nonlocal errors
        try:new=get(source)
        except Exception as e:
            errors+=1;print(f"{source}: échec ({type(e).__name__})",file=sys.stderr);return False
        old=previous.get(source)
        if old is None:
            add(source,source,"Première lecture de la source","initial",new["digest"])
        elif new["digest"]!=old["digest"] or new["links"]!=old["links"]:
            for url,title in new["links"].items():
                if old["links"].get(url)!=title:
                    add(source,url,title,"lien nouveau ou modifié",hashlib.sha256(title.encode()).hexdigest())
            add(source,source,"Contenu de la source modifié","modification",new["digest"])
        state[source]=new
        return True
    successes=sum(scan(source) for source in SOURCES)
    archive_links=state.get(VOLUBIS_INDEX,{}).get("links",{})
    for source in recent_archives(archive_links):
        successes+=scan(source)
    for path, obj in ((statepath,state),(candidatepath,candidates)):
        path.parent.mkdir(exist_ok=True)
        data=json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
        if not path.exists() or path.read_text()!=data:path.write_text(data)
    if errors:print(f"{errors} sources non consultées ; leur dernier état est conservé",file=sys.stderr)
    print(f"{len(candidates)} candidats cumulés ; aucune fiche publiée automatiquement.")
    return int(successes==0) if require_success else errors
if __name__=="__main__":sys.exit(run(require_success=True))
