-- Synthetic evidence fixture for work.open_jobs
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM job j WHERE j.status = 'open' GROUP BY j.aircraft_id;
