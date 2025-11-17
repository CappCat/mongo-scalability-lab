from flask import Flask, jsonify
from pymongo import MongoClient
import os

app = Flask(__name__)

# Lista de hosts esperados (puedes sobrescribir con la variable de entorno MONGO_HOSTS)
# Formato: host:port,host2:port2
MONGO_HOSTS = os.environ.get('MONGO_HOSTS', 'mongo1:27017,mongo2:27017,mongo3:27017')
HOSTS = [h.strip() for h in MONGO_HOSTS.split(',') if h.strip()]

def try_connect(host: str, timeout_ms: int = 2000):
    """Intenta hacer un `ping` al host MongoDB. Devuelve (True, info) o (False, error)."""
    uri = f"mongodb://{host}"
    client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
    try:
        # El comando ping fuerza la selección y conexión al servidor destino
        client.admin.command('ping')
        # Obtener información mínima del servidor para diagnóstico (opcional)
        try:
            info = client.server_info()
        except Exception:
            info = {"host": host}
        return True, info
    except Exception as e:
        return False, str(e)
    finally:
        try:
            client.close()
        except Exception:
            pass


@app.route('/')
def hello():
    return "Aplicación Escalable con MongoDB!"


@app.route('/status')
def status():
    """Prueba conexión a cada host MongoDB y devuelve cuál respondió.

    Respuesta JSON ejemplo cuando hay conexión:
    {"status":"Conectado","container":"mongo2","details":{...}}

    Si ninguno responde devuelve un error con la lista de intentados.
    """
    tried = []
    reachable = []
    for h in HOSTS:
        ok, info = try_connect(h)
        tried.append(h)
        if ok:
            container_name = h.split(':')[0]
            reachable.append(container_name)
            return jsonify({"status": "Conectado", "container": container_name, "details": info})

    return jsonify({"status": "Error", "message": "No se pudo conectar a ninguno de los hosts", "tried": tried}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
