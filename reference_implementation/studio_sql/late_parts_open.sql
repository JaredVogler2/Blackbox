SELECT j.aircraft_id,COUNT(*) FROM part p JOIN job j ON j.id=p.job_id WHERE p.eta_day>p.required_day AND j.status='open' GROUP BY j.aircraft_id;
