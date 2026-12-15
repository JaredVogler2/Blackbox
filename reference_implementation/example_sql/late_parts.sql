SELECT job_id, COUNT(*) FROM part WHERE eta_day > required_day GROUP BY job_id;
