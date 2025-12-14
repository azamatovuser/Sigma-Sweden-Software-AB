import csv
from database import PostgresClient
from dotenv import load_dotenv
import logging
import psycopg2
import os
from validator import validate_email, validate_price, validate_quantity

load_dotenv()

# -------- LOGGING CONFIGURATION --------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    try:
        logger.info("Connecting to database")
        # -------- CONNECTION TO POSTGRES --------
        db = PostgresClient(
            dbname=os.environ.get("DBNAME"),
            user=os.environ.get("DBUSER"),
            password=os.environ.get("DBPASSWORD"),
        )

        # -------- CREATING ALL TABLES --------
        try:
            logger.info("Creating tables")
            db.create_tables()
        except Exception as e:
            logger.error(f"Failed to create tables, error is {e}")
            db.rollback()
            raise

        # -------- CREATING VIEWS --------
        try:
            logger.info("Creating views")
            db.create_views()
            logger.info("Views created successfully")
        except Exception as e:
            logger.error(f"Failed to create views: {e}")
            db.rollback()
            raise

        # -------- PRODUCTS --------
        try:
            logger.info("Opening the products file")
            with open("files/products_big 1.csv", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                logger.info("Successfully opened the products file")
                logger.info("Inserting products data to database")
                for row in reader:
                    try:
                        product_id = int(row["id"])
                        name = row["name"]
                        price = float(row["price"])

                        if not validate_price(price):
                            logger.error(f"Invalid price for product id={product_id}: {price}")
                            continue

                        db.insert_product(
                            id=product_id,
                            name=name,
                            price=price,
                        )
                        logger.info(f"Successfully inserted product with id={product_id} to database")
                    except Exception as e:
                        logger.error(f"Failed to insert product (id={row['id']}) and error is {e}")
                        db.rollback()
                        raise

        except FileNotFoundError:
            logger.error("Products file not found")
            raise
        except Exception as e:
            logger.error(f"Happened error while opening the products file and error is {e}")

        # -------- USERS --------
        try:
            logger.info("Opening the users file")
            with open("files/users_big 1.csv", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                logger.info("Successfully opened the users file")
                logger.info("Inserting users data to database")
                for row in reader:
                    try:
                        user_id = int(row["id"])
                        name = row["name"]
                        email = row["email"]

                        if not validate_email(email):
                            logger.error(f"Invalid email for user id={user_id}: {email}")
                            continue

                        db.insert_user(
                            id=user_id,
                            name=name,
                            email=email,
                        )
                        logger.info(f"Successfully inserted user with id={user_id} to database")
                    except Exception as e:
                        logger.error(f"Failed to insert user (id={row['id']}) and error is {e}")
                        db.rollback()
                        raise
        except FileNotFoundError:
            logger.error("Users file not found")
            raise
        except Exception as e:
            logger.error(f"Happened error while opening the users file and error is {e}")

        # -------- ORDERS --------
        try:
            logger.info("Opening the orders file")
            with open("files/orders_big 1.csv", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                logger.info("Successfully opened the orders file")
                logger.info("Inserting orders data to database")
                for row in reader:
                    try:
                        order_id = int(row["id"])
                        user_id = int(row["user_id"])
                        product_id = int(row["product_id"])
                        quantity = int(row["quantity"])

                        if not validate_quantity(quantity):
                            logger.error(f"Invalid quantity for order id={order_id}: {quantity}")
                            continue

                        db.insert_order(
                            id=order_id,
                            user_id=user_id,
                            product_id=product_id,
                            quantity=quantity,
                        )
                        logger.info(f"Successfully inserted order with id={order_id} to database")
                    except Exception as e:
                        logger.error(f"Failed to insert order (id={row['id']}) and error is {e}")
                        db.rollback()
                        raise
        except FileNotFoundError:
            logger.error("Orders file not found")
            raise
        except Exception as e:
            logger.error(f"Happened error while opening the orders file and error is {e}")

        db.commit()
        db.close()

    except psycopg2.OperationalError as e:
        logger.error(f"Failed to connect to database, error is {e}")
        raise

if __name__ == "__main__":
    main()
