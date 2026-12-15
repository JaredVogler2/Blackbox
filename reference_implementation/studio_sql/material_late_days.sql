-- Synthetic evidence fixture for material.late_days
SELECT j.aircraft_id AS member, SUM(p.eta_day-p.required_day) AS value FROM part p JOIN job j ON j.id=p.job_id WHERE p.eta_day > p.required_day GROUP BY j.aircraft_id;
