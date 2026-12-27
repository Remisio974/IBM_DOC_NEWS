import json, tempfile
from pathlib import Path
import monitor
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    def base(url):return {"digest":"a","links":{"https://www.ibm.com/support/pages/example":"Example"}}
    assert monitor.run(root,get=base)==0
    before=json.loads((root/"review/candidates.json").read_text())
    assert len(before)==4
    monitor.run(root,get=base)
    assert json.loads((root/"review/candidates.json").read_text())==before
    def changed(url):return {"digest":"b","links":{"https://www.ibm.com/support/pages/example":"Example","https://www.ibm.com/support/pages/new":"New"}}
    monitor.run(root,get=changed)
    after=json.loads((root/"review/candidates.json").read_text())
    assert len(after)==12
    assert all(c["status"]=="à vérifier" for c in after)
    def broken(url):raise OSError()
    assert monitor.run(root,get=broken)==4
    assert json.loads((root/"review/candidates.json").read_text())==after
    assert not (root/"index.json").exists()
print("PASS monitor : premier passage, dédoublonnage, changements, sources indisponibles, aucune publication automatique.")
