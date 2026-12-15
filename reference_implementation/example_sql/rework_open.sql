SELECT j.aircraft_id, SUM(l.hours) FROM labor l JOIN job j ON j.id=l.job_id WHERE l.charge='REWORK' AND j.status='open' GROUP BY j.aircraft_id;
