-- Synthetic evidence fixture for labor.baseline_hours
SELECT j.aircraft_id AS member, SUM(l.hours) AS value FROM labor l JOIN job j ON j.id=l.job_id WHERE l.charge = 'BASE' GROUP BY j.aircraft_id;
