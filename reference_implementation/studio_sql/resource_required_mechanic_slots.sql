-- Synthetic evidence fixture for resource.required_mechanic_slots
SELECT j.aircraft_id AS member, SUM(r.mechanics_required) AS value FROM resource_requirement r JOIN job j ON j.id=r.job_id WHERE j.status='open' GROUP BY j.aircraft_id;
