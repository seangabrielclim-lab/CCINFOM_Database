import mysql.connector


def connect_inventory(username, password):
    try:
        db = mysql.connector.connect(
            host="localhost",
            port=3306,
            user=username,
            password=password,
            database="inventory_test"
        )

        if db.is_connected():
            return db, "Connection successful."

        return None, "Connection failed."

    except mysql.connector.Error as e:
        return None, str(e)