-- Synthetic evidence fixture for schedule.overdue_jobs
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM schedule s JOIN job j ON j.id=s.job_id WHERE j.status='open' AND s.forecast_day>s.planned_day GROUP BY j.aircraft_id;
