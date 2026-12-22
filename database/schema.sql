CREATE DATABASE IF NOT EXISTS foodbridge;

USE foodbridge;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15),
    role ENUM('donor', 'ngo', 'admin') NOT NULL,
    organization_name VARCHAR(150),
    address TEXT,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

USE foodbridge;

CREATE TABLE IF NOT EXISTS donations (
    id INT AUTO_INCREMENT PRIMARY KEY,

    donor_id INT NOT NULL,
    ngo_id INT NULL,

    food_name VARCHAR(150) NOT NULL,
    quantity VARCHAR(100) NOT NULL,

    preparation_time DATETIME NOT NULL,
    pickup_location TEXT NOT NULL,
    safe_consumption_deadline DATETIME NOT NULL,

    description TEXT,

    status ENUM('available', 'accepted', 'rejected')
        DEFAULT 'available',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (donor_id) REFERENCES users(id),
    FOREIGN KEY (ngo_id) REFERENCES users(id)
);