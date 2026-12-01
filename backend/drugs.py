from backend.query_status import STATUS_ERROR, STATUS_EMPTY, STATUS_NOT_EMPTY
import mysql.connector
#Removes duplicated SQL update blocks.
#Preserves database referential integrity.
#Retains automatic availability calculation
#Implements lawful product deletion in the backend.

def is_approved_product(db, product_name):
    cursor = None

    try:
        cursor = db.cursor()

        cursor.execute("""
            SELECT approval_id
            FROM approved_products
            WHERE LOWER(TRIM(product_name)) = %s
            AND is_active = TRUE
            LIMIT 1
        """, (product_name.strip().lower(),))

        return cursor.fetchone() is not None

    except mysql.connector.Error as e:
        print(f"Product validation error: {e}")
        return False

    finally:
        if cursor is not None:
            cursor.close()


def add_drug(db, product_name, product_category,
             product_price, quantity_in_stock,
             minimum_stock_level,
             therapeutic_category=None):

    if product_category != "legal":
        return False

    if not is_approved_product(db, product_name):
        return False

    cursor = db.cursor()

    query = """
        INSERT INTO drugs_record (
            product_name,
            product_category,
            therapeutic_category,
            product_price,
            quantity_in_stock,
            minimum_stock_level
        )
        SELECT
            product_name,
            'legal',
            COALESCE(%s, therapeutic_category),
            %s, %s, %s
        FROM approved_products
        WHERE LOWER(TRIM(product_name)) = %s
        AND is_active = TRUE
    """

    values = (
        therapeutic_category,
        product_price,
        quantity_in_stock,
        minimum_stock_level,
        product_name.strip().lower()
    )

    try:
        cursor.execute(query, values)
        added = cursor.rowcount > 0
        db.commit()
        return added

    except mysql.connector.Error as e:
        db.rollback()
        print(f"Add error: {e}")
        return False

    finally:
        cursor.close()

def del_drug(db, product_code):
    cursor = db.cursor()

    query = """
        DELETE FROM drugs_record
        WHERE product_code = %s
        AND product_category = 'legal'
        AND LOWER(TRIM(product_name)) IN (
        SELECT LOWER(TRIM(product_name))
        FROM approved_products
        WHERE is_active = TRUE
    )
    """

    try:
        cursor.execute(query, (product_code,))
        deleted = cursor.rowcount > 0
        db.commit()
        return deleted

    except mysql.connector.Error as e:
        db.rollback()
        print(e)
        return False

    finally:
        cursor.close()

def update_drug(db, product_code, availability_status,
                product_price, quantity_in_stock):

    cursor = db.cursor()

    query = """
        UPDATE drugs_record
        SET product_price = %s,
            quantity_in_stock = %s
        WHERE product_code = %s
        AND product_category = 'legal'
        AND LOWER(TRIM(product_name)) IN (
            SELECT LOWER(TRIM(product_name))
            FROM approved_products
            WHERE is_active = TRUE
        )
    """

    try:
        cursor.execute(query, (
            product_price,
            quantity_in_stock,
            product_code
        ))

        updated = cursor.rowcount > 0
        db.commit()
        return updated

    except mysql.connector.Error as e:
        db.rollback()
        print(f"Update error: {e}")
        return False

    finally:
        cursor.close()

def get_drug(db, product_code):
    cursor = db.cursor()
    query = """
        SELECT *
        FROM drugs_record
        WHERE product_code = %s
    """
    values = [product_code]
    try:
        cursor.execute(query, values)
        drug = cursor.fetchone()
        if drug:
            return drug, STATUS_NOT_EMPTY
        return drug, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(e)
        return [], STATUS_ERROR
    finally:
        cursor.close()

# this would return a tuple the first element being the drug record itself then second one is if it was successful
def get_all_drugs(db):
    cursor = db.cursor()
    query = """
        SELECT *
        FROM drugs_record
    """
    try:
        cursor.execute(query)
        drugs = cursor.fetchall()
        if drugs:
            return drugs, STATUS_NOT_EMPTY
        return drugs, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(e)
        return [], STATUS_ERROR
    finally:
        cursor.close()


def filtered_by_product_category(db, product_category):
    cursor = db.cursor()
    try:
        query = """
            SELECT product_code, product_name, availability_status
            FROM drugs_record
            WHERE product_category = %s
        """
        values = [product_category]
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

def filtered_by_low_stock(db, ):
    cursor = db.cursor()
    try:
        query = """
            SELECT product_code, product_name, availability_status
            FROM drugs_record
            WHERE quantity_in_stock < minimum_stock_level
        """
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_country(db, source_country):
    cursor = db.cursor()
    try:
        query = """
            SELECT DISTINCT d.product_code, d.product_name, d.availability_status
            FROM drugs_record d
            JOIN resupply_record r ON d.product_code = r.product_code
            JOIN transportation_record t ON r.shipping_code = t.shipping_code
            WHERE t.origin_country = %s
        """
        values = [source_country]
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

def filtered_by_out_of_stock(db):
    cursor = db.cursor()
    try:
        query = """
            SELECT product_code, product_name, availability_status
            FROM drugs_record
            WHERE quantity_in_stock = 0
        """
        cursor.execute(query)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR running filtered view: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()

def filtered_by_period(db, start_date, end_date):
    cursor = db.cursor()
    try:
        query = """
            SELECT DISTINCT d.product_code, d.product_name, d.availability_status
            FROM drugs_record d
            JOIN resupply_record r ON d.product_code = r.product_code
            WHERE COALESCE(r.recent_date_received, r.date_received) BETWEEN %s AND %s
        """
        values = [start_date, end_date]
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





