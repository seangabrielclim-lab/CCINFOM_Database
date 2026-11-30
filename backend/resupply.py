from backend.query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY
import mysql.connector

def add_resupply(db, supply_code, product_code, quantity, date_received, recent_date_received, quantity_received, shipping_code, resupply_status, resupply_id):
    cursor = db.cursor()

    query = """
        INSERT INTO resupply_record(supply_code, product_code, quantity, date_received, recent_date_received, quantity_received, shipping_code, resupply_status, resupply_id)
        VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = [supply_code, product_code, quantity, date_received, recent_date_received, quantity_received, shipping_code, resupply_status, resupply_id]

    try:
        cursor.execute(query, values)
        db.commit()
        return True
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR adding resupply record: {e}")
        return False
    finally:
        cursor.close()

def update_resupply(db, supply_code, quantity_received, resupply_status, recent_date_received):
    cursor = db.cursor()

    query = """
        UPDATE resupply_record
        SET quantity_received = %s, resupply_status = %s, recent_date_received = %s
        WHERE supply_code = %s
    """

    values = [quantity_received, resupply_status, recent_date_received, supply_code]

    try:
        cursor.execute(query, values)
        db.commit()

        if cursor.rowcount > 0:
            return True
        return False
    except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR updating resupply record: {e}")
        return False
    finally:
        cursor.close()    

def delete_resupply(db, supply_code):
     cursor = db.cursor()
     
     query = """
             DELETE FROM resupply_record
             WHERE supply_code = %s
         """
     value = [supply_code]
     try:
        cursor.execute(query, value)
        db.commit()
        if cursor.rowcount >0 :
            return True
        return False
     except mysql.connector.Error as e:
        db.rollback()
        print(f"ERROR deleting resupply record: {e}")
        return False
     finally:
        cursor.close()

def get_resupply(db, supply_code):
    cursor = db.cursor()
    query = """
        SELECT * 
        FROM resupply_record
        WHERE supply_code = %s
    """
    values = [supply_code]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchone()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR fetching resupply record: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def get_all_resupply(db):
    cursor = db.cursor()
    query = """
        SELECT * 
        FROM resupply_record
    """
    values = []
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR fetching all resupply records: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_product(db, product_code):
    cursor = db.cursor()
    query = """
        SELECT supply_code, quantity_received, date_received
        FROM resupply_record
        WHERE product_code = %s
    """
    values = [product_code]
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by product: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_shipment(db):
    cursor = db.cursor()
    query = """
        SELECT rs.shipping_code, rs.product_code, rs.quantity, tr.actual_delivery_date
        FROM resupply_record rs
        JOIN transportation_record tr
        ON rs.shipping_code = tr.shipping_code
        ORDER BY tr.actual_delivery_date
    """
    values = []
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by shipment date: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filter_by_status(db, resupply_status):
    cursor = db.cursor()
    query = """
        SELECT shipping_code, quantity, quantity_received
        FROM resupply_record
    """
    values = []

    if resupply_status in ("complete", "incomplete"):
        query += " WHERE resupply_status = %s"
        values.append(resupply_status)
    
    try:
        cursor.execute(query, values)
        resupply = cursor.fetchall()
        if resupply:
            return resupply, STATUS_NOT_EMPTY
        return resupply, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR filtering by resupply status: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()