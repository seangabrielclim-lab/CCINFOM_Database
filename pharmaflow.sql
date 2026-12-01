
DROP DATABASE IF EXISTS pharmaflow;
CREATE DATABASE pharmaflow;
USE pharmaflow;

-- ============================================================
-- DRUGS
-- ============================================================

CREATE TABLE drugs_record (
    product_code INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    product_category VARCHAR(100) NOT NULL,
    therapeutic_category VARCHAR(100) NOT NULL DEFAULT 'Unclassified',
    product_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    quantity_in_stock INT NOT NULL DEFAULT 0,
    minimum_stock_level INT NOT NULL DEFAULT 5,
    availability_status BOOLEAN
        GENERATED ALWAYS AS (
            quantity_in_stock >= minimum_stock_level
        ) STORED,
    CHECK (product_price >= 0),
    CHECK (quantity_in_stock >= 0),
    CHECK (minimum_stock_level >= 0)
);

-- ============================================================
-- CUSTOMERS
-- ============================================================

CREATE TABLE customers (
    customer_code INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    contact_number VARCHAR(20),
    customer_type ENUM('illegal', 'legal') DEFAULT 'legal',
    registration_date DATE,
    country VARCHAR(150) NOT NULL,
    age INT NOT NULL
);

-- ============================================================
-- SALES
-- shipping_code is linked to transportation_record after both
-- tables have been created.
-- ============================================================

CREATE TABLE sales_record (
    transaction_code INT AUTO_INCREMENT,
    product_code INT,
    customer_code INT,
    quantity_sold INT DEFAULT 0,
    date_sold DATE NOT NULL,
    shipping_code INT DEFAULT NULL,
    order_status ENUM('pending', 'completed') NOT NULL DEFAULT 'pending',
    order_destination VARCHAR(100) NOT NULL,
    PRIMARY KEY (transaction_code, product_code),
    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_code)
        REFERENCES drugs_record(product_code)
        ON DELETE CASCADE,
    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_code)
        REFERENCES customers(customer_code)
        ON DELETE CASCADE
);

ALTER TABLE sales_record
ADD UNIQUE INDEX idx_transaction_code (transaction_code);

CREATE TABLE transportation_record (
    shipping_code INT AUTO_INCREMENT PRIMARY KEY,
    delivery_company_name VARCHAR(150) NOT NULL,
    transportation_method ENUM('air', 'sea', 'land') NOT NULL,
    transported_quantity INT NOT NULL,

    origin_country VARCHAR(100) NOT NULL,
    origin_city VARCHAR(100) NOT NULL,

    destination_country VARCHAR(100) NOT NULL,
    destination_city VARCHAR(100) NOT NULL,

    dispatch_date DATE NOT NULL,
    expected_delivery_date DATE NOT NULL,
    actual_delivery_date DATE,

    delivery_status ENUM(
        'preparing',
        'packaged',
        'en route',
        'partial',
        'completed'
    ) NOT NULL DEFAULT 'preparing',

    shipping_cost DECIMAL(10, 2) NOT NULL,
    delivery_type ENUM('resupply', 'order') NOT NULL,
    transaction_code INT DEFAULT NULL,

    UNIQUE KEY uq_transport_transaction (transaction_code),
    CONSTRAINT fk_sales_transportation
		FOREIGN KEY (transaction_code)
		REFERENCES sales_record(transaction_code)
		ON DELETE CASCADE
);

ALTER TABLE sales_record
ADD CONSTRAINT fk_sales_shipping
FOREIGN KEY (shipping_code)
REFERENCES transportation_record(shipping_code)
ON DELETE CASCADE;

-- ============================================================
-- RESUPPLY
-- Deleting a transportation record also deletes the associated
-- resupply record. Deleting a drug remains restricted when sales
-- or resupply records still reference it.
-- ============================================================

CREATE TABLE resupply_record (
    supply_code INT AUTO_INCREMENT PRIMARY KEY,
    product_code INT,
    quantity INT DEFAULT 0,
    date_received DATE,
    recent_date_received DATE,
    quantity_received INT DEFAULT 0,
    shipping_code INT,
    resupply_status ENUM('complete', 'incomplete', 'locked')
        DEFAULT 'incomplete',
    resupply_id INT NOT NULL,

    CONSTRAINT fk_resupply_product
        FOREIGN KEY (product_code)
        REFERENCES drugs_record(product_code)
        ON DELETE CASCADE,

    CONSTRAINT fk_resupply_shipping
        FOREIGN KEY (shipping_code)
        REFERENCES transportation_record(shipping_code)
        ON DELETE CASCADE
);

-- ============================================================
-- APPROVED PRODUCTS
-- ============================================================

CREATE TABLE IF NOT EXISTS approved_products (
    approval_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL UNIQUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    therapeutic_category VARCHAR(100) NOT NULL DEFAULT 'Unclassified'
);

-- ============================================================
-- SEED DATA
-- ============================================================

-- Drugs
INSERT INTO drugs_record
    (product_name, product_category, product_price,
     quantity_in_stock, minimum_stock_level)
VALUES
    ('paracetamol', 'legal', 5.50, 500, 500),
    ('warfarin', 'legal', 22.00, 5, 5),
    ('fexofenadine', 'legal', 95.00, 5, 5),
    ('etoricoxib', 'legal', 94.00, 5, 5),
    ('epinephrine', 'legal', 145.00, 5, 5),
    ('2,4-dichlorobenzyl alcohol', 'legal', 73.00, 60, 60),
    ('Ibuprofen', 'legal', 17.00, 100, 100),
    ('hyoscine n butyl bromide', 'legal', 114.00, 150, 150),
    ('lactase', 'legal', 298.00, 100, 100),
    ('amlodipine', 'legal', 41.00, 700, 700);

-- Customers (codes 1-10)
INSERT INTO customers
    (customer_name, contact_number, customer_type, registration_date, country, age)
VALUES
    ('optimus prime',    '0917-482-6305', 'legal',   '2000-02-15', 'America',  40),
    ('Megatron',         '0928-615-7943', 'legal',   '2000-05-14', 'America',  41),
    ('soundwave',        '0935-271-8460', 'legal',   '1984-01-01', 'Spain',    38),
    ('jazz',             '0946-803-1257', 'legal',   '2002-09-06', 'Brazil',   36),
    ('grimlock',         '0951-739-2846', 'legal',   '1985-10-17', 'Scotland', 45),
    ('Walter White',     '0962-418-5730', 'illegal', '2005-04-04', 'Canada',   50),
    ('Jessie Pinkman',   '0975-826-1943', 'illegal', '2005-05-04', 'Canada',   25),
    ('Gus Fring',        '0981-354-7629', 'illegal', '1970-08-18', 'Mexico',   45),
    ('Mike Ehrmantraut', '0992-647-3185', 'illegal', '2001-09-27', 'America',  64),
    ('Saul Goodman',     '0908-193-5274', 'illegal', '2000-10-31', 'America',  42);


INSERT INTO sales_record
    (product_code, customer_code, quantity_sold, date_sold,
     order_status, order_destination)
VALUES
    (1,  1,  200, '2026-02-01', 'completed', 'Houston, America'),
    (2,  2,    3, '2026-02-14', 'completed', 'Dallas, America'),
    (3,  3,    2, '2026-04-09', 'completed', 'Taguig City (pickup)'),
    (4,  4,    3, '2026-05-02', 'completed', 'Sao Paulo, Brazil'),
    (5,  5,    4, '2026-06-17', 'completed', 'Glasgow, Scotland'),
    (6,  6,   40, '2026-07-04', 'completed', 'Toronto, Canada'),
    (7,  7,    8, '2026-08-11', 'completed', 'Taguig City (pickup)'),
    (8,  8,   60, '2026-10-06', 'completed', 'Mexico City, Mexico'),
    (9,  9,   30, '2026-10-28', 'pending',   'Albuquerque, America'),
    (10, 10, 100, '2026-11-25', 'pending',   'Albuquerque, America');


INSERT INTO transportation_record
    (delivery_company_name, transportation_method, transported_quantity,
     origin_country, origin_city, destination_country, destination_city,
     dispatch_date, expected_delivery_date, actual_delivery_date,
     delivery_status, shipping_cost, delivery_type, transaction_code)
VALUES
    -- Resupply shipments
    ('PharmaAir Cargo',  'air', 500, 'India',       'Mumbai',     'Philippines', 'Manila',
     '2026-01-05', '2026-01-12', '2026-01-12', 'completed', 1850.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea',  15, 'Germany',     'Hamburg',    'Philippines', 'Manila',
     '2026-01-20', '2026-02-03', '2026-02-10', 'partial',    760.00, 'resupply', NULL),
    ('PharmaAir Cargo',  'air',  30, 'Switzerland', 'Zurich',     'Philippines', 'Manila',
     '2026-02-10', '2026-02-18', '2026-02-18', 'completed',  980.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea',  10, 'Singapore',   'Singapore',  'Philippines', 'Manila',
     '2026-02-20', '2026-03-05', '2026-03-12', 'partial',    640.00, 'resupply', NULL),
    ('PharmaAir Cargo',  'air',  20, 'America',     'Memphis',    'Philippines', 'Manila',
     '2026-03-25', '2026-04-01', '2026-04-01', 'completed', 2100.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea', 120, 'Philippines', 'Cebu City',  'Philippines', 'Manila',
     '2026-04-15', '2026-04-22', '2026-04-22', 'completed',  450.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea', 200, 'China',       'Shanghai',   'Philippines', 'Manila',
     '2026-04-20', '2026-05-14', '2026-05-20', 'partial',   1200.00, 'resupply', NULL),
    ('PharmaAir Cargo',  'air', 150, 'Japan',       'Tokyo',      'Philippines', 'Manila',
     '2026-06-02', '2026-06-09', '2026-06-09', 'completed', 1320.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea', 200, 'Belgium',     'Antwerp',    'Philippines', 'Manila',
     '2026-11-20', '2026-12-20', NULL,         'preparing', 1650.00, 'resupply', NULL),
    ('BlueWave Freight', 'sea', 700, 'India',       'Chennai',    'Philippines', 'Manila',
     '2026-07-25', '2026-08-15', '2026-08-15', 'completed', 2300.00, 'resupply', NULL),

    -- Order shipments
    ('TransPacific Air Freight', 'air', 200, 'Philippines', 'Manila', 'America',  'Houston',
     '2026-02-03', '2026-02-10', '2026-02-09', 'completed', 1450.00, 'order', 1),
    ('TransPacific Air Freight', 'air',   3, 'Philippines', 'Manila', 'America',  'Dallas',
     '2026-02-16', '2026-02-22', '2026-02-22', 'completed',  620.00, 'order', 2),
    ('BlueWave Freight',         'sea',   3, 'Philippines', 'Manila', 'Brazil',   'Sao Paulo',
     '2026-05-05', '2026-06-10', '2026-06-12', 'completed',  540.00, 'order', 4),
    ('TransPacific Air Freight', 'air',   4, 'Philippines', 'Manila', 'Scotland', 'Glasgow',
     '2026-06-19', '2026-06-26', '2026-06-25', 'completed',  890.00, 'order', 5),
    ('BlueWave Freight',         'sea',  40, 'Philippines', 'Manila', 'Canada',   'Toronto',
     '2026-07-06', '2026-08-05', '2026-08-03', 'completed',  710.00, 'order', 6),
    ('BlueWave Freight',         'sea',  60, 'Philippines', 'Manila', 'Mexico',   'Mexico City',
     '2026-10-08', '2026-11-05', '2026-11-04', 'completed',  830.00, 'order', 8),
    ('BlueWave Freight',         'sea',  30, 'Philippines', 'Manila', 'America',  'Albuquerque',
     '2026-11-02', '2026-11-20', NULL,         'en route',   780.00, 'order', 9),
    ('PharmaAir Cargo',          'air', 100, 'Philippines', 'Manila', 'America',  'Albuquerque',
     '2026-11-28', '2026-12-15', NULL,         'preparing', 1100.00, 'order', 10);

UPDATE sales_record AS s
JOIN transportation_record AS t
    ON t.transaction_code = s.transaction_code
SET s.shipping_code = t.shipping_code;

-- Resupply records (shipping codes 1-10)
INSERT INTO resupply_record
    (product_code, quantity, date_received, recent_date_received,
     quantity_received, shipping_code, resupply_status, resupply_id)
VALUES
    (1,  500, '2026-01-12', '2026-01-12', 500,  1, 'complete',   1001),
    (2,   20, '2026-02-03', '2026-02-10',  15,  2, 'incomplete', 1002),
    (3,   30, '2026-02-18', '2026-02-18',  30,  3, 'complete',   1003),
    (4,   25, '2026-03-05', '2026-03-12',  10,  4, 'incomplete', 1004),
    (5,   20, '2026-04-01', '2026-04-01',  20,  5, 'complete',   1005),
    (6,  120, '2026-04-22', '2026-04-22', 120,  6, 'complete',   1006),
    (7,  300, '2026-05-14', '2026-05-20', 200,  7, 'incomplete', 1007),
    (8,  150, '2026-06-09', '2026-06-09', 150,  8, 'complete',   1008),
    (9,  200, NULL,         NULL,           0,  9, 'locked',     1009),
    (10, 700, '2026-08-15', '2026-08-15', 700, 10, 'complete',  1010);

-- Approved products
INSERT IGNORE INTO approved_products
    (product_name, therapeutic_category)
VALUES
    ('paracetamol', 'Analgesic'),
    ('warfarin', 'Anticoagulant'),
    ('fexofenadine', 'Antihistamine'),
    ('etoricoxib', 'NSAID'),
    ('epinephrine', 'Adrenergic Agonist'),
    ('2,4-dichlorobenzyl alcohol', 'Antiseptic'),
    ('ibuprofen', 'NSAID'),
    ('hyoscine n butyl bromide', 'Antispasmodic'),
    ('lactase', 'Digestive Enzyme'),
    ('amlodipine', 'Calcium Channel Blocker'),
    ('cetirizine', 'Antihistamine'),
    ('vitamin d', 'Vitamin'),
    ('growee', 'Vitamin');

-- Set therapeutic categories for the seeded drug records.
UPDATE drugs_record
SET therapeutic_category = CASE LOWER(product_name)
    WHEN 'paracetamol' THEN 'Analgesic'
    WHEN 'warfarin' THEN 'Anticoagulant'
    WHEN 'fexofenadine' THEN 'Antihistamine'
    WHEN 'etoricoxib' THEN 'NSAID'
    WHEN 'epinephrine' THEN 'Adrenergic Agonist'
    WHEN '2,4-dichlorobenzyl alcohol' THEN 'Antiseptic'
    WHEN 'ibuprofen' THEN 'NSAID'
    WHEN 'hyoscine n butyl bromide' THEN 'Antispasmodic'
    WHEN 'lactase' THEN 'Digestive Enzyme'
    WHEN 'amlodipine' THEN 'Calcium Channel Blocker'
    ELSE therapeutic_category
END
WHERE product_category = 'legal';

-- ============================================================
-- VERIFICATION
-- ============================================================

-- SHOW TABLES;

-- SELECT
--     s.transaction_code,
--     s.product_code,
--     s.shipping_code,
--     t.delivery_type,
--     t.delivery_company_name
-- FROM sales_record AS s
-- LEFT JOIN transportation_record AS t
--     ON s.shipping_code = t.shipping_code
-- ORDER BY s.transaction_code;

-- SELECT
--     r.supply_code,
--     r.product_code,
--     r.shipping_code,
--     r.resupply_status
-- FROM resupply_record AS r
-- ORDER BY r.supply_code;
