import mysql.connector
from query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY

def add_transpo_record(db, shipping_code, transportation_method,
    delivery_company, transported_quantity, origin_country,
    origin_city, origin_address, destination_country, destination_city,
    destination_address, dispatch_date, expected_delivery_date,
    actual_delivery_date, delivery_status, shipping_cost, delivery_type,
    transaction_code=None):
    cursor = db.cursor()

    query = """
        INSERT INTO transportation_record (
            shipping_code, transportation_method,
            delivery_company, transported_quantity, origin_country,
            origin_city, origin_address, destination_country, destination_city,
            destination_address, dispatch_date, expected_delivery_date,
            actual_delivery_date, delivery_status, shipping_cost, delivery_type, transaction_code
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = [
        shipping_code, transportation_method,
        delivery_company, transported_quantity, origin_country,
        origin_city, origin_address, destination_country, destination_city,
        destination_address, dispatch_date, expected_delivery_date,
        actual_delivery_date, delivery_status, shipping_cost, delivery_type, transaction_code]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR adding transportation record: {e}")
        return False
    finally:
        cursor.close()

def del_transpo(db, shipping_code):
    cursor = db.cursor()
    try:
        query = """
            DELETE FROM transportation_record 
            WHERE shipping_code = %s
        """
        values = [shipping_code]
        cursor.execute(query, values)
        if cursor.rowcount > 0:
            return True
        return False
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR adding transportation record: {e}")
        return False
    finally:
        cursor.close()

def update_transpo(db, shipping_code, actual_delivery_date, transported_quantity, delivery_status):
    cursor = db.cursor()

    query = """
        UPDATE transportation_record
        SET actual_delivery_date = %s, transported_quantity = %s, delivery_status = %s
        WHERE shipping_code = %s
        VALUES (%s, %s, %s, %s)
    """
    values = [actual_delivery_date, transported_quantity, delivery_status, shipping_code]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR adding transportation record: {e}")
        return False
    finally:
        cursor.close()

def get_transportation(db, shipping_code):
    cursor = db.cursor()

    query = """
        SELECT *
        FROM transportation_record
        WHERE shipping_code = %s
    """
    values = [shipping_code]

    try:
        cursor.execute(query, values)
        record = cursor.fetchone()
        if record:
            return record, STATUS_NOT_EMPTY
        return record, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR fetching transportation record: {e}")
        return None, STATUS_ERROR
    finally:
        cursor.close()


def get_all_transportations(db):
    cursor = db.cursor()

    query = """
        SELECT *
        FROM transportation_record
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR fetching all transportation records: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_method(db, transportation_method):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, transportation_record, transportation_method
        FROM transportation_record
        WHERE transportation_method = %s
    """
    values = [transportation_method]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by transportation method: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_origin(db, origin_country):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, origin_country
        FROM transportation_record
        WHERE origin_country = %s
    """
    values = [origin_country]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by origin country: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_destination(db, destination_country):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, destination_country
        FROM transportation_record
        WHERE destination_country = %s
    """
    values = [destination_country]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by destination country: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_delayed(db):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, destination_country, delivery_status
        FROM transportation_record
        WHERE delivery_status <> 'completed' AND CURDATE() > expected_delivery_date
    """
    try:
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering delayed shipments: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_in_transit(db):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, origin_country, destination_country, delivery_status
        FROM transportation_record
        WHERE delivery_status = 'en route'
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering in-transit shipments: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_completed(db):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, destination_country, delivery_status
        FROM transportation_record
        WHERE delivery_status = 'completed'
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering completed deliveries: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_dispatch_month(db, dispatch_month, dispatch_year):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, destination_country, dispatch_date
        FROM transportation_record
        WHERE MONTH(dispatch_date) = %s AND YEAR(dispatch_date) = %s
    """
    values = [dispatch_month, dispatch_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by dispatch month: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_delivery_type(db, delivery_type):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, delivery_company_name, destination_country, delivery_type
        FROM transportation_record
        WHERE delivery_type = %s
    """
    values = [delivery_type]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by delivery type: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()