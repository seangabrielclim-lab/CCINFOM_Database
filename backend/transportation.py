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