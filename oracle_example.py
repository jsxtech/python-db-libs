# python oracledb library example

# Import the python-oracledb module (successor to the deprecated cx_Oracle)
import oracledb
import os


def main():
    conn = None
    cur = None

    try:

        # Connect to Oracle database
        dsn = oracledb.makedsn(
            os.environ.get('ORACLE_HOST', 'localhost'),
            int(os.environ.get('ORACLE_PORT', '1521')),
            service_name=os.environ.get('ORACLE_DB', 'XEPDB1')
        )
        conn = oracledb.connect(
            user=os.environ.get('ORACLE_USER', 'username'),
            password=os.environ.get('ORACLE_PASSWORD', 'password'),
            dsn=dsn
        )

        # Create a cursor object
        cur = conn.cursor()

        try:

            # Create a table with GENERATED ALWAYS AS IDENTITY for auto-increment id
            cur.execute('''CREATE TABLE demo_users(
                            id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                            name VARCHAR2(20),
                            email VARCHAR2(30))''')

        except oracledb.DatabaseError as e:
            # Only ignore "ORA-00955: name is already used by an existing object".
            # Re-raise anything else (auth failures, network errors, bad SQL, ...).
            (error,) = e.args
            if error.code != 955:
                raise

        # Insert a new row into the user's table
        cur.execute("INSERT INTO demo_users (name, email) VALUES (:1, :2)",
                    ('Jaspal', 'jaspal@mail.com'))

        # commit changes to db
        conn.commit()

        # Execute a SQL query
        cur.execute('SELECT * FROM demo_users')

        # Fetch all rows
        rows = cur.fetchall()

        # Print the results
        for row in rows:
            print(row)

    finally:
        try:
            if cur is not None:
                cur.close()
        finally:
            if conn is not None:
                conn.close()


if __name__ == "__main__":
    main()
