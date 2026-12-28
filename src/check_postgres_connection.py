import getpass
import psycopg

with psycopg.connect(
    dbname="growthiq",
    user=getpass.getuser(),
    host="/tmp",
    port=5432,
    connect_timeout=5
) as connection:

    with connection.cursor() as cursor:

        cursor.execute(
            "SELECT current_database(), current_user;"
        )

        result = cursor.fetchone()

        print("Database:", result[0])
        print("Database user:", result[1])
        print("PostgreSQL connected successfully!")