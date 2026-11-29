# PharmaFlow — Inventory Integration Demo

## Requirements

- Python 3.12
- MySQL Server
- CustomTkinter
- MySQL Connector for Python

## 1. Install Dependencies

```powershell
py -m pip install customtkinter mysql-connector-python
```

## 2. Database Setup

Execute the following in MySQL Workbench using an authorized account:

```sql
CREATE DATABASE IF NOT EXISTS inventory_test;

USE inventory_test;

CREATE TABLE IF NOT EXISTS sample_products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    quantity INT NOT NULL
);

INSERT IGNORE INTO sample_products VALUES
    (1, 'Bandages', 100),
    (2, 'Vitamin C', 50),
    (3, 'Thermometer', 25);
```

## 3. Run the Application

```powershell
py inventory_login.py
```

Enter your authorized MySQL credentials.

## 4. Implemented Features

- Database login and logout
- Dashboard navigation
- Add, update, delete, and view records
- Search and filtering
- Automatic product information lookup
- Input validation
- Delete confirmation
- Dynamic inventory summary report

## 5. Scope

This implementation is a separate lawful inventory demonstration using the `inventory_test` database. It does not modify or replace the original PharmaFlow backend.