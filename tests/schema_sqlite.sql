-- SQLite twin of schema.sql, used only so tests run without a database server.
CREATE TABLE customers (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE recipients (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL REFERENCES customers(id), full_name TEXT NOT NULL, country TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE (id, customer_id));
CREATE TABLE transfers (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL REFERENCES customers(id), recipient_id INTEGER NOT NULL, amount NUMERIC NOT NULL CHECK (amount > 0), fee NUMERIC NOT NULL, total NUMERIC NOT NULL, status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')), created_at TEXT NOT NULL, FOREIGN KEY (recipient_id, customer_id) REFERENCES recipients (id, customer_id));
INSERT INTO customers (full_name, email) VALUES ('Tendai Moyo','t@example.com'),('Rudo Chikafu','r@example.com');
INSERT INTO recipients (customer_id, full_name, country) VALUES (1,'Grace Moyo','ZW'),(2,'Tariro Chikafu','ZW');
