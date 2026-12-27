import pymysql
from getpass import getpass

try:
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password=getpass("Enter MySQL password: "),
        port=3306
    )

    cursor = connection.cursor()

    cursor.execute("""
        CREATE DATABASE IF NOT EXISTS scamshield_ai
        CHARACTER SET utf8mb4
        COLLATE utf8mb4_unicode_ci
    """)

    print("ScamShield AI database created successfully!")

    cursor.close()
    connection.close()

except pymysql.MySQLError as e:
    print("Database creation failed:", e)