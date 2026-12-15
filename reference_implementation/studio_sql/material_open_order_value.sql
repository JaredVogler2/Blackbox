-- Synthetic evidence fixture for material.open_order_value
SELECT j.aircraft_id AS member, SUM(o.quantity*o.unit_cost) AS value FROM order_detail o JOIN part p ON p.id=o.part_id JOIN job j ON j.id=p.job_id WHERE j.status='open' GROUP BY j.aircraft_id;
