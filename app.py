"""Punto de entrada de la aplicación web.

Levantar el servidor (desde la raíz del proyecto, con el .env configurado):

    python app.py
    # o bien
    flask --app app run

y abrir http://127.0.0.1:5000 en el navegador.
"""

import os

from paqueteria import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5000")),
        # El modo depuración muestra trazas técnicas; solo para desarrollo.
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
