-- Synthetic evidence fixture for labor.remaining_planned_hours
SELECT j.aircraft_id AS member, SUM(j.planned) AS value FROM job j WHERE j.status = 'open' GROUP BY j.aircraft_id;
