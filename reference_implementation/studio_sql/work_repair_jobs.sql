-- Synthetic evidence fixture for work.repair_jobs
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM work_order w JOIN job j ON j.id=w.job_id WHERE w.work_type = 'repair' GROUP BY j.aircraft_id;
