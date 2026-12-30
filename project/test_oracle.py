import oracledb

username = "SYSTEM"
password = "gayiii@28"
host = "localhost"
port = 1521
service_name = "FREE"

dsn = f"{host}:{port}/{service_name}"

try:
    connection = oracledb.connect(
        user=username,
        password=password,
        dsn=dsn
    )

    print("Oracle Database connected successfully!")

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")

    rows = cursor.fetchall()

    for row in rows:
        print(row)

    print("Student inserted successfully!")

    cursor.close()
    connection.close()

except Exception as e:
    print("Error:")
    print(e)