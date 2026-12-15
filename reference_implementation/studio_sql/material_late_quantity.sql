-- Synthetic evidence fixture for material.late_quantity
SELECT j.aircraft_id AS member, SUM(o.quantity) AS value FROM order_detail o JOIN part p ON p.id=o.part_id JOIN job j ON j.id=p.job_id WHERE p.eta_day > p.required_day GROUP BY j.aircraft_id;
