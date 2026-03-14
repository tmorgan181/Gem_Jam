import mysql.connector as sql_conn

database = sql_conn.connect(
	host="localhost",
	user="root",
	passwd="rootpassword")

database.close()

print(database)