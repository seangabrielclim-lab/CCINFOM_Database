import mysql.connector
from query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY

FISCAL_QUARTERS = {
    1 : (1,2,3),
    2 : (4,5,6),
    3 : (7,8,9),
    4 : (10,11,12)
}

def get_quarter_months(quarter):
    return FISCAL_QUARTERS.get(quarter)

def product_demand_report(db, quarter, fiscal_year):
    months = get_quarter_months(quarter)
    if not months:
        print(f"Invalid quarter: {quarter}")
        return [], STATUS_ERROR

    cursor = db.cursor()
    query = """
        SELECT d.product_name, SUM(s.quantity_sold) AS total_quantity_ordered
        FROM sales_distribution s
        JOIN drugs_record d ON s.product_code = d.product_code
        WHERE MONTH(s.order_date) IN (%s, %s, %s)
          AND YEAR(s.order_date) = %s
        GROUP BY d.product_name
        ORDER BY d.product_name
    """
    values = [months[0], months[1], months[2], fiscal_year]

    try:
        cursor.execute(query, values)
        records = cursor.fetchall()
        if records:
            return records, STATUS_NOT_EMPTY
        return records, STATUS_EMPTY
    except mysql.connector.Error as e:
        print(f"ERROR in generating product demand report: {e}")
        return [], STATUS_ERROR
    finally:
        cursor.close()



