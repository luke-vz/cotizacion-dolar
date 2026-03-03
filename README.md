# Cotización Dólar BNA -> Neon

Este proyecto busca la cotización oficial del dólar (Compra/Venta) desde el sitio del Banco de la Nación Argentina (BNA) y la guarda en una base de datos PostgreSQL en Neon.

## Requisitos

- Python 3.x
- Una cuenta en [Neon.tech](https://neon.tech) con una base de datos creada.

## Instalación

1. Clona o descarga este repositorio.
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Configura las variables de entorno:
   - Copia `.env.example` a `.env`.
   - Edita `.env` y coloca tu `DATABASE_URL` de Neon.

## Uso

1. **Configurar la base de datos:**
   Ejecuta el script para crear la tabla necesaria:
   ```bash
   python setup_db.py
   ```

2. **Obtener y guardar la cotización:**
   Ejecuta el script principal:
   ```bash
   python main.py
   ```