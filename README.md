# mongo-scalability-lab

Práctica: Despliegue Escalable: MongoDB en Contenedores con Balanceo de Carga

Contenido del repositorio:

- `docker/docker-compose.yml` - configuración para levantar 3 contenedores de MongoDB, la aplicación y el balanceador Nginx.
- `docker/nginx/nginx.conf` - configuración de Nginx como balanceador para la aplicación web.
- `app/Dockerfile` - imagen para la aplicación Flask.
- `app/app.py` - aplicación web simple que consulta MongoDB.
- `app/requirements.txt` - dependencias Python para la app.
- `scripts/load_test.py` - script de pruebas de carga básico.

Requisitos previos

- Docker y Docker Compose instalados
- (Opcional) Python 3.8+ para ejecutar el script de carga localmente

Instrucciones rápidas

1) Desde la raíz del repo:

```powershell
# Levantar servicios
docker-compose -f docker/docker-compose.yml up -d --build

# Ver contenedores
docker ps
```

2) Probar la aplicación

- App: http://localhost:5000
- Balanceador (Nginx): http://localhost

3) Ejecutar pruebas de carga (localmente o dentro de un contenedor con Python):

```powershell
python scripts/load_test.py --url http://localhost/status --requests 200 --concurrency 10
```

Notas

- Hay que descargar la librería de requests mediante pip con el comando

```powershell
pip install requests
Instalar dependencias Python locales (opcional)
----------------------------------------

La aplicación expone el endpoint `/status` que intenta conectarse a los hosts Mongo listados en la variable de entorno `MONGO_HOSTS` (por defecto `mongo1:27017,mongo2:27017,mongo3:27017`).

- Si alguno de los contenedores Mongo responde, el endpoint devolverá un JSON indicando el contenedor que respondió, por ejemplo:

```json
{"status":"Conectado","container":"mongo2","details":{}}
```

- Si ninguno responde, devolverá un error 500 y la lista de hosts intentados.

Probar el comportamiento al detener contenedores
------------------------------------------------

Puedes detener uno de los contenedores Mongo para ver cómo reacciona la app:

```powershell
# Detener mongo2
docker stop mongo2

# Comprobar el endpoint
Invoke-RestMethod http://localhost:5000/status

# Volver a arrancarlo (si quieres recuperarlo)
docker start mongo2
```

Comportamiento esperado:

- Si `mongo2` estaba respondiendo y lo detienes, una nueva llamada a `http://localhost:5000/status` debería devolver otro contenedor disponible (por ejemplo `mongo1`) si existe alguno que responda.
- Si detienes todos los contenedores Mongo, `/status` devolverá un error indicando que no pudo conectarse a ninguno.

Ver logs de los contenedores
---------------------------

Para depurar o ver qué está pasando en los contenedores usa los siguientes comandos (PowerShell):

```powershell
# Ver logs de un contenedor en particular (ej. mongo1)
docker logs mongo1

# Seguir los logs en tiempo real (-f)
docker logs -f webapp

# Ver logs de todos los servicios definidos en docker-compose
docker-compose -f docker/docker-compose.yml logs

# Seguir logs de todos los servicios (útil para debug)
docker-compose -f docker/docker-compose.yml logs -f
```


