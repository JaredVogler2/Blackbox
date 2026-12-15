-- Deliberately wrong: repeats planned hours for each labor event.
SELECT j.aircraft_id, SUM(j.planned) FROM job j JOIN labor l ON l.job_id=j.id GROUP BY j.aircraft_id;
