import psycopg

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "root",
    "dbname": "client_service_2"
}

SQL = """
SELECT
    c.id,
    c.name,
    c.surname,
    (
        SELECT ARRAY_AGG(p.phone ORDER BY p.phone)
        FROM phone p
        WHERE p.client_id = c.id
    ) AS phones
FROM client c
WHERE c.id = %s;
"""

with psycopg.connect(**DB_CONFIG) as conn:
    with conn.cursor() as cursor:
        cursor.execute(SQL, (2,))
        rows = cursor.fetchall()
        print("Результат:")
        for row in rows:
            print(row)