import mysql.connector
from mysql.connector import Error


# --------------------------------------------------------------------
# CONFIGURE YOUR DATABASE CONNECTION HERE
# --------------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",     # ← change if needed
    "database": "atliq_tshirts"
}


def get_connection():
    """Create MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)


def run_query(sql: str):
    """
    Run a SELECT SQL query and return:
      - success flag
      - result OR error message
    """
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return True, rows

    except Error as e:
        return False, str(e)
