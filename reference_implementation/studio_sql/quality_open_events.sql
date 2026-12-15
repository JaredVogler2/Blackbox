-- Synthetic evidence fixture for quality.open_events
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM quality q JOIN job j ON j.id=q.job_id WHERE q.state='open' GROUP BY j.aircraft_id;
