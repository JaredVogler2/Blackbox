"""Validate phase dependency graph and required release gates without packages."""
import json
from pathlib import Path
def validate():
    root=Path(__file__).resolve().parents[1]/"prompt_build_series"
    m=json.loads((root/"manifest.json").read_text())
    phases={p["id"]:p for p in m["phases"]}
    assert len(phases)==len(m["phases"]) and len(phases)>=26
    visited=set();visiting=set()
    def visit(k):
        assert k in phases,"unknown phase "+k
        assert k not in visiting,"cycle "+k
        if k in visited:return
        visiting.add(k)
        p=phases[k];assert (root/p["file"]).is_file(),p["file"]
        for d in p["depends_on"]:visit(d)
        visiting.remove(k);visited.add(k)
    for k in phases:visit(k)
    assert {"24","25"}<=set(phases["23"]["depends_on"])
    assert "24" in phases["25"]["depends_on"]
    for key in ("acceptance_appendix","performance_appendix","gitlab_appendix"):assert (root/m[key]).is_file(),key
    print("Validated",len(phases),"phases; final audit depends on performance and GitLab gates.")
if __name__=="__main__":validate()
