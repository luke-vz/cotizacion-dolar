import os
import requests
from bs4 import BeautifulSoup
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BNA_URL = "https://www.bna.com.ar/Cotizador/MonedasHistorico"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
}

def fetch_usd_rate():
    """
    Scrapes the official USD exchange rate from BNA website.
    """
    try:
        response = requests.get(BNA_URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for the date
        date_div = soup.find('div', class_='titulo-cotizador')
        if date_div:
            # "Fecha: 3/3/2026"
            date_text = date_div.text.replace('Fecha:', '').strip()
            # BNA usually uses d/m/Y or d/m/y format.
            date_obj = datetime.strptime(date_text, "%d/%m/%Y")
        else:
            date_obj = datetime.now()

        # Find the USD row
        table = soup.find('table', class_='table table-bordered cotizador')
        if not table:
            print("Table not found in HTML.")
            return None
            
        rows = table.find_all('tr')
        usd_data = None
        for row in rows:
            cells = row.find_all('td')
            if cells and "Dolar U.S.A" in cells[0].text:
                compra = float(cells[1].text.replace(',', '.'))
                venta = float(cells[2].text.replace(',', '.'))
                usd_data = {
                    "fecha": date_obj.date(),
                    "compra": compra,
                    "venta": venta
                }
                break
        
        return usd_data
        
    except Exception as e:
        print(f"Error fetching USD rate: {e}")
        return None

def store_in_neon(data):
    """
    Stores the exchange rate data in the Neon PostgreSQL database.
    """
    if not data:
        return
        
    database_url = os.getenv("DATABASE_URL")
    database_schema = os.getenv("DB_SCHEMA")
    if not database_url:
        print("Error: DATABASE_URL not found in .env file.")
        return

    try:
        conn = psycopg2.connect(database_url)
        cur = conn.cursor()
        
        insert_query = f"""
        INSERT INTO {database_schema}.cotizacion_dolar (fecha, compra, venta)
        VALUES (%s, %s, %s)
        ON CONFLICT (fecha) DO UPDATE
        SET compra = EXCLUDED.compra,
            venta = EXCLUDED.venta;
        """
        cur.execute(insert_query, (data['fecha'], data['compra'], data['venta']))
        conn.commit()
        print(f"Successfully stored USD rate for {data['fecha']}: Compra {data['compra']}, Venta {data['venta']}")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error storing data in database: {e}")

if __name__ == "__main__":
    print("Fetching USD exchange rate from BNA...")
    usd_rate = fetch_usd_rate()
    if usd_rate:
        print(f"Found USD Rate: {usd_rate}")
        store_in_neon(usd_rate)
    else:
        print("Failed to retrieve exchange rate data.")
