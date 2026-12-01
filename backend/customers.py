from backend.query_status import STATUS_ERROR, STATUS_EMPTY, STATUS_NOT_EMPTY
import mysql.connector

def add_customer(db, customer_name, contact_info, address, type, age):
    cursor = db.cursor()

    query = """
        INSERT INTO customers(customer_name, contact_number, country, customer_type, age)
        VALUES(%s, %s, %s, %s, %s)
    """
    values = [customer_name, contact_info, address, type, age]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except mysql.connector.Error as e:
        db.rollback()
        print(e)
        return False
    finally:
        cursor.close()


def del_customer(db, customer_id):
    success = False
    cursor = db.cursor()

    query = """
        DELETE FROM customers
        WHERE customer_code = %s
    """
    values = [customer_id]

    try:
        cursor.execute(query, values)
        db.commit()
        if cursor.rowcount > 0:
            success = True
        return success
    except mysql.connector.Error as e:
        db.rollback()
        print(e)
        return success
    finally:
        cursor.close()


def update_customer(db, customer_id, customer_name, contact_info, address, age, type):
    success = False
    cursor = db.cursor()

    query = """
        UPDATE customers
        SET customer_name = %s, contact_number = %s, country = %s, age = %s, customer_type = %s
        WHERE customer_code = %s
    """
    values = [customer_name, contact_info, address, age, type, customer_id]

    try:
        cursor.execute(query, values)
        db.commit()
        if cursor.rowcount > 0:
            success = True
        return success
    except mysql.connector.Error as e:
        db.rollback()
        print(e)
        return success
    finally:
        cursor.close()


def get_customer(db, customer_id):
    cursor = db.cursor()

    query = """
        SELECT *
        FROM customers
        WHERE customer_code = %s
    """
    values = [customer_id]

    try:
        cursor.execute(query, values)
        customer = cursor.fetchone()
        if customer:
            return customer, STATUS_NOT_EMPTY
        return customer, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(e)
        return None, STATUS_ERROR
    finally:
        cursor.close()


def get_all_customers(db):
    cursor = None

    try:
        cursor = db.cursor()

        query = """
            SELECT customer_code,
                   customer_name,
                   customer_type,
                   registration_date,
                   country,
                   age
            FROM customers
            WHERE customer_type = 'legal'
            ORDER BY customer_code
        """

        cursor.execute(query)
        records = cursor.fetchall()

        if records:
            return records, STATUS_NOT_EMPTY

        return [], STATUS_EMPTY

    except mysql.connector.Error as e:
        print(e)
        return [], STATUS_ERROR

    finally:
        if cursor is not None:
            cursor.close()

def filtered_by_country(db, country):
    cursor = db.cursor()
    try:
        query = """
            SELECT customer_code, customer_name, age, contact_number, country
            FROM customers
            WHERE country = %s
        """
        values = [country]
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_customer_type(db, customer_type):
    cursor = db.cursor()
    try:
        query = """
            SELECT customer_code, customer_name, age, contact_number, customer_type
            FROM customers
            WHERE customer_type = %s
        """
        values = [customer_type]
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_month(db, order_month, order_year):
    cursor = db.cursor()
    try:
        query = """
            SELECT DISTINCT c.customer_code, c.customer_name, c.age, c.contact_number, s.order_date
            FROM customers c
            JOIN sales_distribution s ON c.customer_code = s.customer_code
            WHERE MONTH(s.order_date) = %s AND YEAR(s.order_date) = %s
        """
        values = [order_month, order_year]
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()
