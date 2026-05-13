-- Esquema equivalente a mysql/book_db.sql para PostgreSQL
CREATE TABLE IF NOT EXISTS book_form (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    address VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    guests INTEGER NOT NULL,
    arrivals DATE NOT NULL,
    leaving DATE NOT NULL
);
