import psycopg2


class PostgresClient:
    def __init__(self, *, dbname, user, password, host="localhost", port=5432):
        self.conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
        )
        self.cursor = self.conn.cursor()

    def create_tables(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                price NUMERIC(10, 2) NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                CONSTRAINT fk_user
                    FOREIGN KEY (user_id) REFERENCES users(id),
                CONSTRAINT fk_product
                    FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """
        )

    def create_views(self):
        self.cursor.execute("""
        CREATE OR REPLACE VIEW users_extended AS
        SELECT
            u.id AS user_id,
            u.name AS user_name,
            u.email,
            COUNT(o.id) AS order_count,
            COALESCE(SUM(o.quantity * p.price), 0) AS total_spent,
            COALESCE(AVG(o.quantity * p.price), 0) AS avg_spent
        FROM users u
        LEFT JOIN orders o ON u.id = o.user_id
        LEFT JOIN products p ON o.product_id = p.id
        GROUP BY u.id, u.name, u.email;

        CREATE OR REPLACE VIEW orders_extended AS
        SELECT
            o.id AS order_id,
            o.user_id,
            u.name AS user_name,
            o.product_id,
            p.name AS product_name,
            o.quantity,
            p.price,
            (o.quantity * p.price) AS total_price_per_order
        FROM orders o
        JOIN users u ON o.user_id = u.id
        JOIN products p ON o.product_id = p.id;
        """)

    def insert_order(self, *, id, user_id, product_id, quantity):
        self.cursor.execute(
            """
            INSERT INTO orders (id, user_id, product_id, quantity)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (id, user_id, product_id, quantity),
        )

    def insert_product(self, *, id, name, price):
        self.cursor.execute(
            """
            INSERT INTO products (id, name, price)
            VALUES (%s, %s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (id, name, price),
        )

    def insert_user(self, *, id, name, email):
        self.cursor.execute(
            """
            INSERT INTO users (id, name, email)
            VALUES (%s, %s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (id, name, email),
        )

    def commit(self):
        self.conn.commit()

    def close(self):
        self.cursor.close()
        self.conn.close()
