# python psycopg2 library example

# import psycopg2
import psycopg2
import os


def main():
    conn = None
    cur = None

    try:
        #  Connect to a PostgreSQL database
        conn = psycopg2.connect(
            dbname=os.environ.get('PG_DB', 'database'),
            user=os.environ.get('PG_USER', 'username'),
            password=os.environ.get('PG_PASSWORD', 'password'),
            host=os.environ.get('PG_HOST', 'localhost'),
            port=int(os.environ.get('PG_PORT', '5432'))
        )

        # Create cursor object to execute database commands and queries
        cur = conn.cursor()

        # Create a table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS demo_users (
                id serial PRIMARY KEY,
                name varchar(50),
                email varchar(50)
            )
        """)

        # Insert data into a table
        cur.execute("INSERT INTO demo_users (name, email) VALUES (%s, %s) ",
                    ("Jaspal", "jaspal@mail.com"))

        # Commit changes to the database
        conn.commit()

        # Query the database for all demo users
        cur.execute("SELECT * FROM demo_users")
        rows = cur.fetchall()

        # Print the results
        print(rows)

    finally:
        try:
            if cur is not None:
                cur.close()
        finally:
            if conn is not None:
                conn.close()


if __name__ == "__main__":
    main()
