# Travel Agency — Flask + PostgreSQL

Aplicación web de agencia de viajes con **Flask**, plantillas HTML, archivos estáticos (CSS, JS, imágenes) y **API REST** para reservas. La base de datos es **PostgreSQL** mediante **psycopg2** (sin ORM).

Los textos de contacto, reseñas y pie de página en las plantillas son **ficticios** (dominio `example.com`, teléfonos reservados 555, etc.) para poder publicar el código en un repositorio público sin datos personales reales.

## Requisitos

- Python 3.10 o superior (recomendado 3.12)
- PostgreSQL con una base creada y la tabla de reservas configurada (por defecto se espera `book_form` con columnas compatibles con la API)
- Cuenta de [GitHub](https://github.com) si vas a publicar el repositorio

## Estructura del proyecto

```
travel/
├── app.py                 # Aplicación Flask (rutas web + API)
├── requirements.txt       # Dependencias Python
├── .env.example            # Plantilla de variables (copiar a .env)
├── .gitignore              # Evita subir .env y secretos
├── README.md               # Este archivo
├── static/                 # CSS, JS e imágenes servidos en /static/...
│   ├── css/
│   ├── js/
│   └── images/             # Coloca aquí logo, fondos, etc.
├── templates/              # Páginas HTML (Jinja2 mínimo para STATIC_ROOT)
├── postman/                # Colección Postman para la API
└── postgresql/             # Script SQL de referencia (opcional)
```

## Configuración local

1. Clona o copia el proyecto en tu máquina.

2. Crea el entorno virtual (opcional pero recomendado):

   ```bash
   python -m venv .venv
   ```

   Actívalo:

   - **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
   - **macOS / Linux:** `source .venv/bin/activate`

3. Instala dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Copia las variables de entorno y edítalas:

   ```bash
   cp .env.example .env
   ```

   En **Windows (CMD):** `copy .env.example .env`  
   En **Windows (PowerShell):** `Copy-Item .env.example .env`

   Ajusta al menos **`PGDATABASE`**, **`PGUSER`**, **`PGPASSWORD`** y, si aplica, **`BOOK_TABLE`** para que coincidan con tu PostgreSQL.

5. Coloca las **imágenes** del sitio en `static/images/` (logo, fondos de cabecera, paquetes, etc.) para que carguen correctamente junto con `static/css/` y `static/js/`.

## Cómo ejecutar la aplicación

Desde la carpeta raíz del proyecto (donde está `app.py`):

```bash
python app.py
```

O con el launcher de Windows:

```bash
py -3 app.py
```

Por defecto la app escucha en **`http://127.0.0.1:5000`** (o el valor de **`PORT`** en `.env`).

### Rutas web

| Ruta        | Descripción   |
|------------|----------------|
| `/`        | Inicio         |
| `/about`   | Acerca de      |
| `/package` | Paquetes       |
| `/book`    | Formulario de reserva |

### API REST (JSON)

Prefijo común: **`/api/v1`**

| Método   | Ruta                         | Descripción        |
|----------|------------------------------|--------------------|
| `GET`    | `/health`                    | Comprobación       |
| `GET`    | `/api/v1/bookings`          | Listar reservas    |
| `POST`   | `/api/v1/bookings`          | Crear reserva      |
| `GET`    | `/api/v1/bookings/<id>`     | Detalle            |
| `PATCH`  | `/api/v1/bookings/<id>`     | Actualizar parcial |
| `DELETE` | `/api/v1/bookings/<id>`     | Eliminar           |

Cuerpo de creación (ejemplo): `name`, `email`, `phone`, `address`, `location`, `guests`, `arrivals`, `leaving` (fechas en formato `YYYY-MM-DD`).

## Postman

Importa en Postman el archivo:

`postman/Travel_API.postman_collection.json`

La variable de colección **`baseUrl`** debe apuntar a tu servidor (por ejemplo `http://127.0.0.1:5000`).

## Subir el proyecto a GitHub

1. Crea un repositorio nuevo en GitHub (sin README si ya tienes uno local, o elige fusionar después).

2. En la carpeta del proyecto, inicializa Git si aún no existe:

   ```bash
   git init
   ```

3. Asegúrate de **no** versionar secretos: el archivo **`.env`** debe estar listado en **`.gitignore`** (ya incluido en este proyecto). Solo sube **`.env.example`** como referencia. No subas **`.venv/`** ni contraseñas en el código.

4. Añade archivos y haz el primer commit:

   ```bash
   git add .
   git commit -m "Primer commit: Travel Agency Flask + PostgreSQL"
   ```

5. Enlaza el remoto (sustituye `TU_USUARIO` y `TU_REPO`):

   ```bash
   git remote add origin https://github.com/TU_USUARIO/TU_REPO.git
   git branch -M main
   git push -u origin main
   ```

Si GitHub te pide autenticación, usa un **Personal Access Token** o **SSH** según la documentación actual de GitHub.

## Licencia y créditos

El pie de página indica que es una **plantilla de demostración**. Añade aquí la licencia que elijas para tu fork (por ejemplo MIT) si lo publicas como código abierto.
