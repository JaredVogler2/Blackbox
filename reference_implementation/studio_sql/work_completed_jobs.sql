-- Synthetic evidence fixture for work.completed_jobs
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM job j WHERE j.status = 'complete' GROUP BY j.aircraft_id;
