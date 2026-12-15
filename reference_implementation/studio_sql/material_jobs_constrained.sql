-- Synthetic evidence fixture for material.jobs_constrained
SELECT j.aircraft_id AS member, COUNT(DISTINCT j.id) AS value FROM part p JOIN job j ON j.id=p.job_id WHERE p.eta_day > p.required_day AND j.status = 'open' GROUP BY j.aircraft_id;
