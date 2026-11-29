import mysql.connector


def init_database():
    def init_database(user, password, host="localhost", database="pharmaflow", port=3306):
        try:
            db = mysql.connector.connect(
                host=host,
                user=user,
                passwd=password,
                database=database,
                port=port,
            )

            if db.is_connected:
                print("Succesfully connected")
                return db, "Succesfully connected"
        except mysql.connector.Error as e:
            print(f"failed to connect. {e}")
            if (str(e) == "1045 (28000): Access denied for user 'root'@'localhost' (using password: YES)"):
                msg = "Wrong Password"
            elif (str(e) == "1045 (28000): Access denied for user 'root'@'localhost' (using password: NO)"):
                msg = "Enter a password"
            else:
                msg = f"Error : {e}"
            return None, msg

def get_all_tables(db):
    cursor = db.cursor()
    cursor.execute("SHOW TABLES")
    for table in cursor.fetchall():
        print(table)

    cursor.close()