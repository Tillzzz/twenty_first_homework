import psycopg
from psycopg import sql


DB_POSTG = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "root",
    "dbname": "postgres"
}

DB_NAME = "courses_students"

DB_STUD = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "root",
    "dbname": DB_NAME
}

#Створення БД
def create_database():
    with psycopg.connect(**DB_POSTG) as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(DB_NAME)
                )
            )
            print("База даних створена")

#Створення таблиць
def create_tables():
    with psycopg.connect(**DB_STUD) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE student (
                    id SERIAL PRIMARY KEY,
                    surname VARCHAR(50),
                    name VARCHAR(50),
                    patronymic VARCHAR(50),
                    email VARCHAR(100)
                );
            """)

            cur.execute("""
                CREATE TABLE course (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(100),
                    description TEXT
                );
            """)

            cur.execute("""
                CREATE TABLE student_course (
                    student_id INT REFERENCES student(id),
                    course_id INT REFERENCES course(id),
                    PRIMARY KEY (student_id, course_id)
                );
            """)
        conn.commit()
        print("Таблиці створені")

#Додавання даних
def insert_data():
    with psycopg.connect(**DB_STUD) as conn:
        with conn.cursor() as cur:

            students = [
                ("Іванов", "Іван", "Іванович", "ivanov@gmail.com"),
                ("Петренко", "Петро", "Петрович", "petrenko@gmail.com"),
                ("Сидоренко", "Олена", "Сергіївна", "sydorenko@gmail.com"),
                ("Коваль", "Марія", "Ігорівна", "koval@gmail.com"),
                ("Бондар", "Андрій", "Миколайович", "bondar@gmail.com")
            ]

            cur.executemany("""
                INSERT INTO student (surname, name, patronymic, email)
                VALUES (%s, %s, %s, %s)
            """, students)

            courses = [
                ("Python", "Програмування на Python"),
                ("PostgreSQL", "Реляційні бази даних"),
                ("Web", "Web-розробка"),
                ("Data Science", "Аналіз даних"),
                ("DevOps", "CI/CD та інфраструктура")
            ]

            cur.executemany("""
                INSERT INTO course (title, description)
                VALUES (%s, %s)
            """, courses)

            relations = [
                (1, 1), (1, 2), (1, 3),
                (2, 1), (2, 4),
                (3, 2), (3, 3),
                (4, 5),
                (5, 1), (5, 2), (5, 5)
            ]

            cur.executemany("""
                INSERT INTO student_course (student_id, course_id)
                VALUES (%s, %s)
            """, relations)

        conn.commit()
        print("Дані додані")

def select_students():
    query = """
    SELECT
        s.id,
        s.surname,
        s.name,
        s.patronymic,
        s.email,
        COUNT(sc.course_id) AS course_count,
        COALESCE(
            ARRAY_AGG(c.title ORDER BY c.title)
            FILTER (WHERE c.title IS NOT NULL),
            '{}'
        ) AS courses
    FROM student s
    LEFT JOIN student_course sc ON sc.student_id = s.id
    LEFT JOIN course c ON c.id = sc.course_id
    GROUP BY s.id
    ORDER BY s.surname;
    """

    with psycopg.connect(**DB_STUD) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()

            print("\nСТУДЕНТИ:")
            for r in rows:
                print(r)

def select_courses():
    query = """
    SELECT
        c.id,
        c.title,
        c.description,
        COUNT(sc.student_id) AS student_count,
        COALESCE(
            ARRAY_AGG(
                s.surname || ' ' || s.name
                ORDER BY s.surname
            )
            FILTER (WHERE s.id IS NOT NULL),
            '{}'
        ) AS students
    FROM course c
    LEFT JOIN student_course sc ON sc.course_id = c.id
    LEFT JOIN student s ON s.id = sc.student_id
    GROUP BY c.id
    ORDER BY c.title;
    """

    with psycopg.connect(**DB_STUD) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()

            print("\nКУРСИ:")
            for r in rows:
                print(r)

if __name__ == "__main__":
    try:
        create_database()
    except Exception:
        print("База вже існує")

    create_tables()
    insert_data()
    select_students()
    select_courses()