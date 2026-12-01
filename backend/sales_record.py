from backend.query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY
import mysql.connector

def add_transaction(db, product_code, customer_code, quantity_sold, date_sold, shipping_code, order_destination):
    cursor = db.cursor()

    query = """
        INSERT INTO sales_record(product_code, customer_code, quantity_sold, date_sold, shipping_code, order_destination)
        VALUES(%s, %s, %s, %s, %s, %s)
    """
    values = [product_code, customer_code, quantity_sold, date_sold, shipping_code, order_destination]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except  mysql.connector.Error as e:
        db.rollback()
        print(e)
        return False
    finally:
        cursor.close()


def update_transaction(db, transaction_code, product_code, customer_code, quantity_sold, date_sold, shipping_code, status):
    success = False
    cursor = db.cursor()

    query = """
        UPDATE sales_record
        SET product_code = %s, customer_code = %s, quantity_sold = %s, date_sold = %s, shipping_code = %s, order_status = %s 
        WHERE transaction_code = %s
    """

    values = [product_code, customer_code, quantity_sold, date_sold, shipping_code, status, transaction_code]

    try:
        cursor.execute(query, values)
        db.commit()

        if cursor.rowcount > 0:
            success = True
        return success
    except mysql.connector.Error as e:
        db.rollback()
        return success

    finally:
        cursor.close()


def delete_transaction(db, transaction_code):
    success = False
    cursor = db.cursor()

    query = """
             DELETE FROM sales_record
             WHERE transaction_code = %s
         """
    value = [transaction_code]
    try:
        cursor.execute(query, value)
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


def get_transaction(db, transaction_code):
    cursor = db.cursor()
    query = """
        SELECT * 
        FROM sales_record
        WHERE transaction_code = %s
    """
    values = [transaction_code]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()
        
def get_shipping(db, shipping_code):
    cursor = db.cursor()
    query = """
        SELECT * 
        FROM sales_record
        WHERE shipping_code = %s
    """
    values = [shipping_code]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def get_all_transactions(db):
    cursor = db.cursor()
    query = """
        SELECT * 
        FROM sales_record
    """
    values = []
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_destination(db, destination_country):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, s.order_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr 
        ON s.shipping_code = tr.shipping_code
        WHERE tr.destination_country = %s
    """
    values = [destination_country]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_date(db, date_sold):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, s.order_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr 
        ON s.shipping_code = tr.shipping_code
        WHERE s.date_sold = %s
    """
    values = [date_sold]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_status(db, status):
    cursor = db.cursor()
    
    query = """
        SELECT s.transaction_code, s.product_code, s.order_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr 
        ON s.shipping_code = tr.shipping_code
        WHERE s.order_status = %s
    """
    values = [status]

    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_quantity(db, quantity_sold):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, s.order_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr 
        ON s.shipping_code = tr.shipping_code
        WHERE s.quantity_sold = %s
    """
    values = [quantity_sold]

    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_pending(db):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, tr.delivery_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr
        ON s.shipping_code = tr.shipping_code
        WHERE tr.delivery_status = 'packaged'
    """
    values = []

    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filter_by_customer(db, customer_code):
    cursor = db.cursor()
    query = """
        SELECT *
        FROM sales_record 
        WHERE customer_code = %s
    """
    values = [customer_code]

    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        db.rollback()
        return [], STATUS_ERROR
    finally:
        cursor.close()