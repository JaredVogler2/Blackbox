"""Fictional additional domains, deterministic from the reference jobs."""
def extend_fixture(c):
    c.executescript("""
    CREATE TABLE schedule(job_id TEXT PRIMARY KEY REFERENCES job(id), planned_day INTEGER NOT NULL, forecast_day INTEGER NOT NULL, actual_day INTEGER, priority INTEGER NOT NULL);
    CREATE TABLE quality(id TEXT PRIMARY KEY, job_id TEXT NOT NULL REFERENCES job(id), severity TEXT NOT NULL, state TEXT NOT NULL, disposition_hours REAL NOT NULL);
    CREATE TABLE order_detail(part_id TEXT PRIMARY KEY REFERENCES part(id), supplier TEXT NOT NULL, quantity INTEGER NOT NULL, unit_cost REAL NOT NULL);
    CREATE TABLE work_order(job_id TEXT PRIMARY KEY REFERENCES job(id), work_type TEXT NOT NULL, area TEXT NOT NULL);
    CREATE TABLE resource_requirement(job_id TEXT PRIMARY KEY REFERENCES job(id), mechanics_required INTEGER NOT NULL, tool TEXT NOT NULL);
    CREATE INDEX quality_job ON quality(job_id);
    CREATE INDEX order_supplier ON order_detail(supplier);
    INSERT INTO schedule SELECT id, 10+position*4, 10+position*4+(CAST(substr(id,-5) AS INTEGER)%11)-3,
       CASE WHEN status='complete' THEN 10+position*4+(CAST(substr(id,-5) AS INTEGER)%7)-2 ELSE NULL END,
       1+CAST(substr(id,-5) AS INTEGER)%3 FROM job;
    INSERT INTO quality SELECT id||'-Q1',id,CASE WHEN CAST(substr(id,-5) AS INTEGER)%17=0 THEN 'major' ELSE 'minor' END,
       CASE WHEN status='complete' THEN 'closed' ELSE 'open' END, 1+CAST(substr(id,-5) AS INTEGER)%5
       FROM job WHERE CAST(substr(id,-5) AS INTEGER)%7=0;
    INSERT INTO order_detail SELECT p.id, 'SUP-'||printf('%02d',(CAST(substr(j.id,-5) AS INTEGER)+CAST(substr(p.id,-1) AS INTEGER))%9+1),
       1+CAST(substr(j.id,-5) AS INTEGER)%4, 20+CAST(substr(j.id,-5) AS INTEGER)%200
       FROM part p JOIN job j ON j.id=p.job_id;
    INSERT INTO work_order SELECT id,CASE WHEN CAST(substr(id,-5) AS INTEGER)%9=0 THEN 'repair' ELSE 'baseline' END,
       CASE position WHEN 0 THEN 'structure' WHEN 1 THEN 'systems' WHEN 2 THEN 'interior' ELSE 'integration' END FROM job;
    INSERT INTO resource_requirement SELECT id,1+CAST(substr(id,-5) AS INTEGER)%3,
       'TOOL-'||printf('%02d',CAST(substr(id,-5) AS INTEGER)%15+1) FROM job;
    """)
