-- Synthetic evidence fixture for schedule.forecast_slip_days
SELECT j.aircraft_id AS member, SUM(s.forecast_day-s.planned_day) AS value FROM schedule s JOIN job j ON j.id=s.job_id WHERE j.status='open' AND s.forecast_day>s.planned_day GROUP BY j.aircraft_id;
