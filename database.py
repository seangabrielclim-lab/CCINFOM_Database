import mysql.connector


def init_database(user, password, host="localhost", database="pharmaflow", port=3306):
    try:
        db = mysql.connector.connect(
            host=host,
            user=user,
            passwd=password,
            database=database,
            port=port,
        )
        if db.is_connected():
            print("Successfully connected")
            return db
    except mysql.connector.Error as e:
        print(f"Failed to connect: {e}")
    return None

def get_all_tables(db):
    cursor = db.cursor()
    cursor.execute("SHOW TABLES")
    for table in cursor.fetchall():
        print(table)

    cursor.close()