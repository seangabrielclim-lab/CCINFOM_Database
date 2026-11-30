CREATE DATABASE IF NOT EXISTS pharmaflow;
use pharmaflow;

create table drugs_record(
	product_code INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    product_category VARCHAR(100) NOT NULL,
    product_price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    quantity_in_stock INT NOT NULL DEFAULT 0,
    minimum_stock_level INT NOT NULL DEFAULT 5,
    availability_status BOOLEAN 
    GENERATED ALWAYS AS (
        quantity_in_stock >= minimum_stock_level
    ) STORED,
    
    CHECK(product_price >= 0),
    CHECK(quantity_in_stock >= 0),
    CHECK(minimum_stock_level >= 0)
);    

create table customers(
	customer_code INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    contact_number VARCHAR(20),
    customer_type ENUM ('illegal', 'legal') DEFAULT 'legal',
    registration_date DATE,
    country VARCHAR(150) NOT NULL,
    age INT NOT NULL 
);

create table sales_record(
	transaction_code INT AUTO_INCREMENT,
    product_code INT,
    PRIMARY KEY (transaction_code, product_code),
    FOREIGN KEY (product_code) REFERENCES drugs_record(product_code),
    customer_code INT,
    FOREIGN KEY (customer_code) REFERENCES customers(customer_code),
    quantity_sold INT DEFAULT 0,
    date_sold DATE NOT NULL,
    shipping_code INT,
    order_status ENUM ('pending', 'completed'
	) NOT NULL DEFAULT 'pending',
    order_destination VARCHAR(100) NOT NULL
);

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
    shipping_cost DECIMAL(10,2) NOT NULL,
    delivery_type ENUM('resupply', 'order') NOT NULL,
    transaction_code INT
);

ALTER TABLE sales_record
ADD UNIQUE INDEX idx_transaction_code (transaction_code);

ALTER TABLE transportation_record 
ADD CONSTRAINT fk_transport_transaction
FOREIGN KEY (transaction_code) REFERENCES sales_record(transaction_code);

create table resupply_record(
	supply_code INT AUTO_INCREMENT PRIMARY KEY,
    product_code INT,
    FOREIGN KEY (product_code) REFERENCES drugs_record(product_code),
    quantity INT DEFAULT 0,
    date_received DATE,
    recent_date_received DATE,
    quantity_received INT DEFAULT 0,
    shipping_code INT,
    FOREIGN KEY (shipping_code) REFERENCES transportation_record(shipping_code),
    resupply_status ENUM('complete', 'incomplete', 'locked') DEFAULT 'incomplete',
    resupply_id INT NOT NULL
    
);

INSERT INTO drugs_record
  (product_name, product_category, product_price, quantity_in_stock, minimum_stock_level)
VALUES
  ('paracetamol', 'painkiller', 5.50, 500, 500),
  ('warfarin', 'anticoagulant', 22.00, 5, 5),
  ('fexofenadine', 'antihistamine', 95.00, 5, 5),
  ('etoricoxib', 'anti-inflammatory', 94.00, 5, 5),
  ('epinephrine', 'adrenergic agonist', 145.00, 5, 5),
  ('2,4-dichlorobenzyl alcohol', 'throat antiseptic', 73.00, 60, 60),
  ('Ibuprofen', 'painkiller', 17.00, 100, 100),
  ('hyoscine n butyl bromide', 'antispasmodic', 114.00, 150, 150),
  ('lactase', 'digestive enzyme supplement', 298.00, 100, 100),
  ('amlodipine', 'antihypertensive', 41.00, 700, 700);

ALTER TABLE sales_record 
ADD CONSTRAINT shipping_code
FOREIGN KEY(shipping_code) REFERENCES transportation_record(shipping_code);

SHOW TABLES;