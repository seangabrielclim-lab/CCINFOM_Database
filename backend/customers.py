from query_status import STATUS_ERROR, STATUS_EMPTY, STATUS_NOT_EMPTY
import mysql.connector

def add_customer(db, customer_id, customer_name, contact_info, address):
    cursor = db.cursor()

    query = """
        INSERT INTO customers_record(customer_id, customer_name, contact_info, address)
        VALUES(%s, %s, %s, %s)
    """
    values = [customer_id, customer_name, contact_info, address]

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
        DELETE FROM customers_record
        WHERE customer_id = %s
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


def update_customer(db, customer_id, customer_name, contact_info, address):
    success = False
    cursor = db.cursor()

    query = """
        UPDATE customers_record
        SET customer_name = %s, contact_info = %s, address = %s
        WHERE customer_id = %s
    """
    values = [customer_name, contact_info, address, customer_id]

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
        FROM customers_record
        WHERE customer_id = %s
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
    cursor = db.cursor()

    query = """
        SELECT *
        FROM customers_record
    """

    try:
        cursor.execute(query)
        customers = cursor.fetchall()
        if customers:
            return customers, STATUS_NOT_EMPTY
        return customers, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(e)
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_viewsdb(db, type_of_view, customer_type = None, country = None, order_month=None, order_year=None):
    cursor = db.cursor()
    try:
        if type_of_view == 1:
            #needs  customer code, name, age, and contact number of customers by country
            query = """
                SELECT customer_code, customer_name, age, contact_number
                FROM customers
                WHERE country = %s
            """
            values = [country]
            cursor.execute(query, values)
            records = cursor.fetchall()
        elif type_of_view == 2:
            query = """
                SELECT customer_code, customer_name, age, contact_number
                FROM customers
                WHERE customer_type = %s
            """
            values = [customer_type]
            cursor.execute(query, values)
            records = cursor.fetchall()
        elif type_of_view == 3:
            # It only said month in the project proposal but I think year should be included
            query = """
                SELECT customer_code, customer_name, age, contact_number
                FROM customers
                MONTH(s.order_date) = %s AND YEAR(s.order_date) = %s
            """
            values = [order_month, order_year]
            cursor.execute(query, values)
            records = cursor.fetchall()
        else:
            print(f"Invalid type_of_view: {type_of_view}")
            return [], STATUS_ERROR

        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()