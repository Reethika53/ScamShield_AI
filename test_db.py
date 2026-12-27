import pymysql
from getpass import getpass

try:
    connection = pymysql.connect(
        host="localhost",
        user="root",
        password=getpass("Enter MySQL password: "),
        port=3306
    )

    print("MySQL connected successfully!")

    connection.close()

except pymysql.MySQLError as e:
    print("Connection failed:", e)