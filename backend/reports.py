import mysql.connector
from backend.query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY

def generate_sales_report(db, quarter, fiscal_year):
    cursor = db.cursor()
    query = """
        SELECT
            d.product_name,
            t.destination_country,
            SUM(s.quantity_sold) AS total_quantity_sold,
            QUARTER(s.date_sold) AS quarter,
            YEAR(s.date_sold) AS fiscal_year
        FROM sales_record s
        JOIN drugs_record d ON s.product_code = d.product_code
        LEFT JOIN transportation_record t ON s.shipping_code = t.shipping_code
        WHERE QUARTER(s.date_sold) = %s AND YEAR(s.date_sold) = %s
        GROUP BY
            d.product_name,
            t.destination_country,
            QUARTER(s.date_sold),
            YEAR(s.date_sold)
        ORDER BY d.product_name, t.destination_country, fiscal_year , quarter
    """
    values = [quarter, fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating sales report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_logistics_report(db, quarter, fiscal_year):
    cursor = db.cursor()
    query = """
        SELECT DISTINCT
            transportation_method,
            QUARTER(actual_delivery_date) AS quarter,
            YEAR(actual_delivery_date) AS fiscal_year
        FROM transportation_record
        WHERE QUARTER(actual_delivery_date) = %s AND YEAR(actual_delivery_date) = %s
        ORDER BY transportation_method
    """
    values = [quarter, fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating logistics report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_supply_distribution_report(db, quarter, fiscal_year):
    cursor = db.cursor()
    query = """
        SELECT
            d.product_name,
            t.destination_country,
            SUM(t.transported_quantity) AS total_transported_quantity,
            QUARTER(t.actual_delivery_date) AS quarter,
            YEAR(t.actual_delivery_date) AS fiscal_year
        FROM transportation_record t
        LEFT JOIN resupply_record r ON t.shipping_code = r.shipping_code
        LEFT JOIN sales_record s ON t.shipping_code = s.shipping_code
        JOIN drugs_record d ON COALESCE(r.product_code, s.product_code) = d.product_code
        WHERE QUARTER(t.actual_delivery_date) = %s AND YEAR(t.actual_delivery_date) = %s
        GROUP BY
            d.product_name,
            t.destination_country,
            QUARTER(t.actual_delivery_date),
            YEAR(t.actual_delivery_date)
        ORDER BY d.product_name, t.destination_country, fiscal_year , quarter
    """
    values = [quarter, fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating supply distribution report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_delivery_status_report(db, month, year):
    cursor = db.cursor()
    query = """
        SELECT
            COUNT(CASE
                WHEN delivery_status = 'completed'
                THEN 1 END) AS completed_deliveries,
            COUNT(CASE
                WHEN delivery_status = 'preparing' AND CURDATE() <= expected_delivery_date
                THEN 1 END) AS pending_deliveries,
            COUNT(CASE
                WHEN delivery_status <> 'completed' AND CURDATE() > expected_delivery_date
                THEN 1 END) AS delayed_deliveries
        FROM transportation_record
        WHERE (
            delivery_status = 'completed'
            AND actual_delivery_date IS NOT NULL
            AND MONTH(actual_delivery_date) = %s
            AND YEAR(actual_delivery_date) = %s
        ) OR (
            delivery_status <> 'completed'
            AND MONTH(expected_delivery_date) = %s
            AND YEAR(expected_delivery_date) = %s
        )
    """
    values = [month, year, month, year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating delivery status report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_transportation_usage_report(db, month, year):
    cursor = db.cursor()
    query = """
        SELECT
            transportation_method,
            COUNT(*) AS total_shipments
        FROM transportation_record
        WHERE MONTH(dispatch_date) = %s AND YEAR(dispatch_date) = %s
        GROUP BY transportation_method
        ORDER BY transportation_method
    """
    values = [month, year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating transportation usage report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_product_demand_report(db, quarter, fiscal_year):
    cursor = db.cursor()
    query = """
        SELECT
            d.product_name,
            SUM(s.quantity_sold) AS total_quantity_ordered,
            QUARTER(s.date_sold) AS quarter,
            YEAR(s.date_sold) AS fiscal_year
        FROM sales_record s
        JOIN drugs_record d ON s.product_code = d.product_code
        WHERE QUARTER(s.date_sold) = %s AND YEAR(s.date_sold) = %s
        GROUP BY
            d.product_name,
            QUARTER(s.date_sold),
            YEAR(s.date_sold)
        ORDER BY d.product_name
    """
    values = [quarter, fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating product demand report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def generate_destination_report(db, quarter, fiscal_year):
    cursor = db.cursor()
    query = """
        SELECT
            destination_country,
            COUNT(*) AS total_shipments,
            SUM(transported_quantity) AS total_supplies_delivered,
            QUARTER(actual_delivery_date) AS quarter,
            YEAR(actual_delivery_date) AS fiscal_year
        FROM transportation_record
        WHERE actual_delivery_date IS NOT NULL AND QUARTER(actual_delivery_date) = %s AND YEAR(actual_delivery_date) = %s
        GROUP BY
            destination_country,
            QUARTER(actual_delivery_date),
            YEAR(actual_delivery_date)
        ORDER BY destination_country
    """
    values = [quarter, fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR generating destination report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def generate_inventory_summary(db):
    cursor = db.cursor()

    query = """
        SELECT product_code,
               product_name,
               quantity_in_stock
        FROM drugs_record
        WHERE product_category = 'legal'
        AND LOWER(product_name) IN (
            'paracetamol', 'warfarin',
            'fexofenadine', 'etoricoxib',
            'epinephrine', 'ibuprofen',
            '2,4-dichlorobenzyl alcohol',
            'hyoscine n butyl bromide',
            'lactase', 'amlodipine'
        )
        ORDER BY product_code
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        return records, (
            STATUS_NOT_EMPTY if records else STATUS_EMPTY
        )

    except mysql.connector.Error as e:
        print(e)
        return [], STATUS_ERROR

    finally:
        cursor.close()