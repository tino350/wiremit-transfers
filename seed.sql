-- Sample data (dates are relative to now so the queries always return rows)
INSERT INTO customers (full_name, email) VALUES
 ('Tendai Moyo',    'tendai@example.com'),
 ('Rudo Chikafu',   'rudo@example.com'),
 ('Farai Ncube',    'farai@example.com'),
 ('Nyasha Dube',    'nyasha@example.com');   -- never sends a transfer

INSERT INTO recipients (customer_id, full_name, country) VALUES
 (1, 'Grace Moyo',     'ZW'),
 (1, 'Peter Moyo',     'ZA'),
 (2, 'Tariro Chikafu', 'ZW'),
 (3, 'Blessing Ncube', 'ZW'),
 (3, 'Kudzai Ncube',   'BW');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1, 1, 100.00, 3.00,  103.00,  'PAID',      NOW() - INTERVAL '40 days'),
 (1, 1, 250.00, 7.50,  257.50,  'PAID',      NOW() - INTERVAL '35 days'),
 (1, 2,  40.00, 2.00,   42.00,  'PENDING',   NOW() - INTERVAL '3 hours'),
 (1, 1, 500.00, 15.00, 515.00,  'PAID',      NOW() - INTERVAL '2 days'),
 (1, 2,  75.00, 2.25,   77.25,  'PENDING',   NOW() - INTERVAL '10 minutes'),
 (2, 3, 1000.00, 30.00, 1030.00,'PAID',      NOW() - INTERVAL '1 day'),
 (2, 3,  20.00, 2.00,   22.00,  'FAILED',    NOW() - INTERVAL '5 days'),
 (2, 3, 150.00, 4.50,  154.50,  'CANCELLED', NOW() - INTERVAL '50 days'),
 (3, 4, 600.00, 18.00, 618.00,  'PENDING',   NOW() - INTERVAL '26 hours'),
 (3, 5, 300.00, 9.00,  309.00,  'PAID',      NOW() - INTERVAL '4 days'),
 (3, 4,  60.00, 2.00,   62.00,  'FAILED',    NOW() - INTERVAL '2 hours'),
 (3, 5, 900.00, 27.00, 927.00,  'PAID',      NOW() - INTERVAL '20 days');
