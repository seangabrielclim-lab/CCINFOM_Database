from query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY
import mysql.connector

def add_transaction(db, transaction_code, product_code, customer_code, quantity_sold, date_sold, shipping_code):
    cursor = db.cursor()

    query = """
        INSERT INTO sales_record(transaction_code, product_code, customer_code, quantity_sold, date_sold, shipping_code)
        VALUES(%s, %s, %s, %s, %s, %s)
    """
    values = [transaction_code, product_code, customer_code, quantity_sold, date_sold, shipping_code]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR adding sales record: {e}")
        return False
    finally:
        cursor.close()

def update_transaction(db, transaction_code, product_code, customer_code, quantity_sold, date_sold, shipping_code):
    cursor = db.cursor()

    query = """
        UPDATE sales_record
        SET product_code, customer_code, quantity_sold, date_sold, shipping_code
        WHERE transaction_code = %s
    """

    values = [product_code, customer_code, quantity_sold, date_sold, shipping_code, transaction_code]

    try:
        cursor.execute(query, values)
        db.commit()

        if cursor.rowcount > 0:
            return True
        return False
    except mysql.connector.Error as e:
        print(f"ERROR updating sales record: {e}")
        return False
    finally:
        cursor.close()    

def delete_transaction(db, transaction_code):
     cursor = db.cursor()
     
     query = """
             DELETE FROM sales_record
             WHERE transaction_code = %s
         """
     value = [transaction_code]
     try:
        cursor.execute(query, value)
        db.commit()
        if cursor.rowcount >0 :
            return True
        return False
     except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR deleting sales record: {e}")
        return False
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
        resupply = cursor.fetchone()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR fetching sales record: {e}")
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
        print(f"ERROR fetching all sales records: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_destination(db, destination_country):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, tr.order_status, s.shipping_code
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
        print(f"ERROR filtering by destination: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_date(db, date_sold):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, tr.order_status, s.shipping_code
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
        print(f"ERROR filtering by date: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_status(db):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, tr.order_status, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr 
        ON s.shipping_code = tr.shipping_code
        WHERE tr.order_status = 'completed' OR tr.order_status = 'preparing'
    """
    values = []
    
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by status: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_quantity(db, quantity_sold):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, tr.order_status, s.shipping_code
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
        print(f"ERROR filtering by quantity sold: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_pending(db):
    cursor = db.cursor()
    query = """
        SELECT s.transaction_code, s.product_code, s.shipping_code
        FROM sales_record s
        JOIN transportation_record tr
        ON s.shipping_code = tr.shipping_code
        WHERE tr.order_status = 'packaged'
    """
    values = []
    
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by pending orders: {e}")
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
        print(f"ERROR filtering by customer: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()    