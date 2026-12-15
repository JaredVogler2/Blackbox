"""Read-only SQL metadata inventory. No query execution, no LLM calls."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlglot
from sqlglot import exp

def inventory(root, dialect=None):
    root=Path(root).resolve()
    if not root.is_dir():
        raise ValueError("input directory missing")
    records=[]
    for f in sorted(root.rglob("*.sql")):
        if f.is_symlink() or not f.resolve().is_relative_to(root):
            continue
        raw=f.read_bytes()
        entry={"path":f.relative_to(root).as_posix(),"sha256":hashlib.sha256(raw).hexdigest(),"status":"discovered"}
        try:
            trees=sqlglot.parse(raw.decode("utf-8"),read=dialect)
            entry["statements"]=[{
                "kind":type(t).__name__,
                "tables":sorted({x.sql(dialect=dialect) for x in t.find_all(exp.Table)}),
                "columns":sorted({x.sql(dialect=dialect) for x in t.find_all(exp.Column)}),
                "joins":[x.sql(dialect=dialect) for x in t.find_all(exp.Join)],
                "filters":[x.sql(dialect=dialect) for x in t.find_all(exp.Where)],
                "groups":[x.sql(dialect=dialect) for x in t.find_all(exp.Group)],
                "normalized":t.sql(dialect=dialect),
                "status":"candidate_only"
            } for t in trees if t is not None]
        except Exception as exc:
            entry.update(status="parse_error",error=type(exc).__name__)
        records.append(entry)
    return records

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root")
    p.add_argument("--dialect")
    p.add_argument("--out",required=True)
    args=p.parse_args()
    out=Path(args.out)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(inventory(args.root,args.dialect),indent=2))
    print(f"Wrote metadata inventory to {out}; no SQL executed")
