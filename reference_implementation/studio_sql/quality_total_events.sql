-- Synthetic evidence fixture for quality.total_events
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM quality q JOIN job j ON j.id=q.job_id WHERE 1=1 GROUP BY j.aircraft_id;
