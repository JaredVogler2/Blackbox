-- Synthetic evidence fixture for material.total_demands
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM part p JOIN job j ON j.id=p.job_id WHERE 1=1 GROUP BY j.aircraft_id;
