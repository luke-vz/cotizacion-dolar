import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def setup_database():
    database_url = os.getenv("DATABASE_URL")
    database_schema = os.getenv("DB_SCHEMA")
    if not database_url:
        print("Error: DATABASE_URL not found in .env file.")
        return

    try:
        conn = psycopg2.connect(database_url)
        cur = conn.cursor()
        
        # Create table if it doesn't exist
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {database_schema}.cotizacion_dolar (
            id SERIAL PRIMARY KEY,
            fecha DATE NOT NULL,
            compra DECIMAL(10, 4) NOT NULL,
            venta DECIMAL(10, 4) NOT NULL,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(fecha)
        );
        """
        cur.execute(create_table_query)
        conn.commit()
        print("Database table 'cotizacion_dolar' is ready.")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error setting up database: {e}")

if __name__ == "__main__":
    setup_database()
