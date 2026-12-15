"""Deterministic fictional manufacturing dataset. No external connections."""
import argparse
import os
import random
import sqlite3
from contextlib import closing
from pathlib import Path

def db_path():
    return Path(os.getenv("BLACKBOX_DB", "blackbox-demo.sqlite")).resolve()

def connect(path=None):
    p = Path(path or db_path())
    if not p.exists():
        raise RuntimeError("Database missing. Run python -m reference_implementation.db")
    c = sqlite3.connect(p)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def seed(path, aircraft=10, jobs=100):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite {path}; choose a new --db path")
    if not 1 <= aircraft <= 100 or not 2 <= jobs <= 10000:
        raise ValueError("aircraft 1..100; jobs 2..10000")
    path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    with closing(sqlite3.connect(path)) as c, c:
        c.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE fixture_info(snapshot TEXT PRIMARY KEY);
        CREATE TABLE aircraft(id TEXT PRIMARY KEY, program TEXT NOT NULL);
        CREATE TABLE job(id TEXT PRIMARY KEY, aircraft_id TEXT NOT NULL REFERENCES aircraft(id), position INTEGER NOT NULL, team TEXT NOT NULL, status TEXT NOT NULL, planned REAL NOT NULL, cert TEXT NOT NULL);
        CREATE TABLE labor(id INTEGER PRIMARY KEY, job_id TEXT NOT NULL REFERENCES job(id), charge TEXT NOT NULL, hours REAL NOT NULL, day TEXT NOT NULL);
        CREATE TABLE part(id TEXT PRIMARY KEY, job_id TEXT NOT NULL REFERENCES job(id), required_day INTEGER NOT NULL, eta_day INTEGER NOT NULL);
        CREATE TABLE dependency(predecessor TEXT NOT NULL REFERENCES job(id), successor TEXT NOT NULL REFERENCES job(id), PRIMARY KEY(predecessor,successor));
        CREATE TABLE mechanic(id TEXT PRIMARY KEY, team TEXT NOT NULL, cert TEXT NOT NULL, available INTEGER NOT NULL);
        CREATE TABLE review(truth_id TEXT PRIMARY KEY, revision INTEGER NOT NULL, decision TEXT NOT NULL, note TEXT NOT NULL);
        CREATE TABLE review_event(id INTEGER PRIMARY KEY, truth_id TEXT NOT NULL, revision INTEGER NOT NULL, decision TEXT NOT NULL, note TEXT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX job_aircraft ON job(aircraft_id);
        CREATE INDEX job_aircraft_status ON job(aircraft_id,status);
        CREATE INDEX job_status_cert ON job(status,cert);
        CREATE INDEX job_team ON job(team);
        CREATE INDEX job_position ON job(position);
        CREATE INDEX labor_charge_job ON labor(charge,job_id);
        CREATE INDEX part_late_job ON part(job_id) WHERE eta_day>required_day;
        CREATE INDEX labor_job ON labor(job_id);
        CREATE INDEX part_job ON part(job_id);
        CREATE INDEX dependency_reverse ON dependency(successor);
        CREATE INDEX job_cert ON job(cert);
        CREATE INDEX mechanic_cert ON mechanic(cert);
        """)
        c.execute("INSERT INTO fixture_info VALUES(?)",(f"synthetic-v2-seed42-{aircraft}x{jobs}",))
        for a in range(1, aircraft+1):
            aid=f"SIM-{a:03}"
            c.execute("INSERT INTO aircraft VALUES(?,?)",(aid,"DEMO"))
            for j in range(jobs):
                jid=f"{aid}-J{j:05}"
                team=f"T{j%8}"
                status="complete" if rng.random()<.45 else "open"
                c.execute("INSERT INTO job VALUES(?,?,?,?,?,?,?)",(jid,aid,min(3,j*4//jobs),team,status,rng.randint(1,12),f"C{j%12:02}"))
                c.executemany("INSERT INTO labor(job_id,charge,hours,day) VALUES(?,?,?,?)",[(jid,"BASE",rng.randint(1,8),"2026-01-01"),(jid,"REWORK",rng.randint(0,5)/2,"2026-01-02")])
                c.executemany("INSERT INTO part VALUES(?,?,?,?)",[(f"{jid}-P{k}",jid,10,10+rng.randint(-3,4)) for k in range(2)])
                for p in sorted({j-1,j-3}):
                    if p>=0:
                        c.execute("INSERT INTO dependency VALUES(?,?)",(f"{aid}-J{p:05}",jid))
        c.executemany("INSERT INTO mechanic VALUES(?,?,?,?)",[(f"M{i:04}",f"T{i%8}",f"C{i%12:02}",int(i%5!=0)) for i in range(120)])
        from .studio_data import extend_fixture
        extend_fixture(c)
        c.execute('ANALYZE')
    return path

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--db",default=str(db_path()))
    ap.add_argument("--aircraft",type=int,default=10)
    ap.add_argument("--jobs",type=int,default=100,help="jobs per aircraft")
    a=ap.parse_args()
    print(seed(a.db,a.aircraft,a.jobs))
