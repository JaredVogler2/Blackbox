-- Synthetic evidence fixture for work.total_jobs
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM job j WHERE 1=1 GROUP BY j.aircraft_id;
