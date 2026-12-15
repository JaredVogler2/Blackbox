-- Synthetic evidence fixture for quality.disposition_hours
SELECT j.aircraft_id AS member, SUM(q.disposition_hours) AS value FROM quality q JOIN job j ON j.id=q.job_id WHERE 1=1 GROUP BY j.aircraft_id;
