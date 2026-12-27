import json, tempfile
from pathlib import Path
import monitor
from publish import validate, markdown

index=monitor.VOLUBIS_INDEX
archive=lambda n:f"https://www.volubis.fr/Pausecaf/PAUSECAF{n}.html"
parser=monitor.Content(index)
parser.feed('''<a href="Pausecaf/PAUSECAF96.html">Pause-café 96</a>
<a href="http://www.volubis.fr/Pausecaf/PAUSECAF94.html#x">Pause-café 94</a>
<a href="https://evil.example/Pausecaf/PAUSECAF97.html">Externe</a>
<a href="https://volubis.fr/other.html">Autre page</a>''')
assert parser.links=={archive(96):"Pause-café 96",archive(94):"Pause-café 94"}
assert not monitor.trusted("https://volubis.fr.evil.example/pausecafe.html")
assert not monitor.trusted("https://volubis.fr@evil.example/pausecafe.html")
assert monitor.recent_archives({archive(n):str(n) for n in range(89,97)})==[archive(n) for n in range(96,90,-1)]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    read=lambda name:json.loads((root/"review"/name).read_text())
    def base(url):
        return {"digest":"a","links":parser.links if url==index else {"https://www.ibm.com/support/pages/example":"Example"}}
    assert monitor.run(root,get=base)==0
    before=read("candidates.json")
    assert len(before)==len(monitor.SOURCES)+2
    monitor.run(root,get=base)
    assert read("candidates.json")==before
    def changed(url):
        if url==archive(96):return {"digest":"b","links":{}}
        return base(url)
    monitor.run(root,get=changed)
    after=read("candidates.json")
    assert len(after)==len(before)+1 and after[-1]["source"]==archive(96)
    assert after[-1]["kind"]=="modification"
    def new_link(url):
        if url==index:return {"digest":"b","links":{**parser.links,archive(97):"Pause-café 97"}}
        return changed(url)
    assert monitor.run(root,get=new_link)==0
    assert {c["source"] for c in read("candidates.json")} >= {archive(97)}
    assert all(c["status"]=="à vérifier" for c in read("candidates.json"))
    previous_state=read("state.json");previous_candidates=read("candidates.json")
    def broken(url):raise OSError()
    assert monitor.run(root,get=broken)==len(monitor.SOURCES)+3
    assert monitor.run(root,get=broken,require_success=True)==1
    assert read("state.json")==previous_state and read("candidates.json")==previous_candidates
    def index_broken(url):
        if url==index:raise OSError()
        return new_link(url)
    assert monitor.run(root,get=index_broken,require_success=True)==0
    assert read("state.json")==previous_state
    assert not (root/"index.json").exists()
d=json.loads((monitor.ROOT/"entries/db-drop-if-exists.json").read_text())
validate(d,d["id"])
assert "Pause-café n° 86" in markdown(d)
d["references"][0]["url"]="https://volubis.fr.evil.example/Pausecaf/PAUSECAF86.html"
try:validate(d,d["id"])
except AssertionError:pass
else:raise AssertionError("URL externe acceptée")
print("PASS : sources, archives, dédoublonnage, changements, pannes, liens autorisés, aucune publication automatique.")
