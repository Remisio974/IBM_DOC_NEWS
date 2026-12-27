#!/usr/bin/env python3
"""Build a public manifest from manually reviewed JSON entries. Never publishes candidates."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse
import datetime

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"rpg", "db", "embedded", "cl", "services", "system", "tools", "modern"}
LANGS = {"rpg", "rpgf", "sql", "cl", "dds", "php", "js", "tsx", "yaml", "sh", "json", "xml", "text"}
VERSIONS = {"7.3", "7.4", "7.5", "7.6"}
def validate(d, name):
    assert isinstance(d, dict) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", d["id"]) and d["id"] == name
    assert type(d["revision"]) is int and d["revision"] >= 1
    assert d["category"] in CATEGORIES and d["lang"] in LANGS
    for key, limit in {"title":240,"summary":2500,"period":100,"before":18000,"after":18000,"source":1000}.items():
        assert isinstance(d[key], str) and d[key].strip() and len(d[key]) <= limit, key
    for key in ("date","publishedAt"):
        assert re.fullmatch(r"\d{4}-\d{2}", d[key])
        datetime.date.fromisoformat(d[key]+"-01")
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", d["updatedAt"])
    datetime.date.fromisoformat(d["updatedAt"])
    assert isinstance(d["versions"], list) and 1 <= len(d["versions"]) <= 4 and len(set(d["versions"])) == len(d["versions"]) and set(d["versions"]) <= VERSIONS
    assert isinstance(d["requirements"], list) and 1 <= len(d["requirements"]) <= 30
    assert all(isinstance(s, str) and s.strip() and len(s) <= 1800 for s in d["requirements"])
    u = urlparse(d["source"]); assert u.scheme == "https" and u.hostname and (u.hostname in ("ibm.com","ibm.biz") or u.hostname.endswith(".ibm.com")) and not u.username and not u.password and not u.port
    refs=d.get("references",[])
    assert isinstance(refs,list) and len(refs)<=10
    for ref in refs:
        assert isinstance(ref,dict) and set(ref)=={"label","url"}
        assert isinstance(ref["label"],str) and 0<len(ref["label"])<=150 and not any(c in ref["label"] for c in "[]\r\n")
        u=urlparse(ref["url"])
        assert u.scheme=="https" and u.hostname in {"volubis.fr","www.volubis.fr"} and not u.username and not u.password and not u.port and not u.query and not u.fragment and re.fullmatch(r"/Pausecaf/PAUSECAF\d+[a-z]*\.html?",u.path,re.I)
def markdown(d):
    def block(s):
        fence = "~" * max(3, max((len(t) for t in re.findall(r"~+", s)),default=0)+1)
        return fence+d["lang"]+"\n"+s+"\n"+fence
    return (f'# {d["title"]}\n\n{d["summary"]}\n\n**{d["period"]}** · IBM i {", ".join(d["versions"])}\n\n'
            f'## Avant\n\n{block(d["before"])}\n\n## Maintenant\n\n{block(d["after"])}\n\n## Prérequis\n\n'
            +"\n".join("- "+x for x in d["requirements"])+f'\n\n[Source IBM]({d["source"]})\n'
            +"".join(f'\n[{x["label"]}]({x["url"]})\n' for x in d.get("references",[])))
def build(root=ROOT, check=False):
    index=root/"index.json";old={r["id"]:r for r in json.loads(index.read_text())["entries"]} if index.exists() else {}
    new=[]; outputs={}
    for p in sorted((root/"entries").glob("*.json")):
        raw=p.read_bytes();assert len(raw)<=65536
        d=json.loads(raw);validate(d,p.stem)
        h=hashlib.sha256(raw).hexdigest();r={"id":d["id"],"revision":d["revision"],"sha256":h,"path":f"entries/{p.name}"}
        prev=old.get(d["id"]);assert not prev or (r["revision"]>=prev["revision"] and (r["revision"]>prev["revision"] or h==prev["sha256"])), "Incrémenter revision avant toute correction"
        new.append(r);outputs[p.with_suffix(".md")]=markdown(d)
    assert 0<len(new)<=2000 and set(old)<=set(x["id"] for x in new), "Le catalogue est additif"
    # Preserve old list order (not part of the hash contract), append new IDs deterministically.
    by={r["id"]:r for r in new};ordered=[by.pop(k) for k in old]+list(by.values())
    outputs[index]=json.dumps({"schema":1,"entries":ordered},ensure_ascii=False,indent=2)+"\n"
    if check:
        for p,data in outputs.items():
            assert p.exists() and p.read_text()==data,f"Regénérer {p.name}"
    else:
        for p,data in outputs.items():p.write_text(data,encoding="utf-8")
    print(f"{len(new)} fiches validées ; index {'vérifié' if check else 'généré'}.")
if __name__=="__main__":
    import sys
    build(check="--check" in sys.argv)
