
import os
import oracledb

username = "SYSTEM"

password = os.environ.get("ORACLE_PASSWORD")

host = "localhost"
port = 1521
service_name = "FREE"

dsn = f"{host}:{port}/{service_name}"


def get_connection():

    if not password:
        raise RuntimeError(
            "ORACLE_PASSWORD environment variable is not set."
        )

    connection = oracledb.connect(
        user=username,
        password=password,
        dsn=dsn
    )

    return connection
