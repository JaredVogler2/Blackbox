-- Synthetic evidence fixture for resource.tool_demand
SELECT j.aircraft_id AS member, COUNT(*) AS value FROM resource_requirement r JOIN job j ON j.id=r.job_id WHERE j.status='open' GROUP BY j.aircraft_id;
