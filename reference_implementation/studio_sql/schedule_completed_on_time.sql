-- Synthetic evidence fixture for schedule.completed_on_time
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM schedule s JOIN job j ON j.id=s.job_id WHERE s.actual_day IS NOT NULL AND s.actual_day <= s.planned_day GROUP BY j.aircraft_id;
