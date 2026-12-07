# VetCare — Sistema de Gestión de Citas Veterinarias (Equipo 2)

Aplicación web de tres capas para gestionar las citas médicas y ver los reportes de la clínica veterinaria **VetCare**. Está hecha con **FastAPI**, **React + Vite** y **PostgreSQL 16 en Neon**, usando SQL escrito a mano y parametrizado (sin ORM).

**URL en producción (Render):** https://vetcare-6iqg.onrender.com

> Render (plan gratuito) apaga la app cuando nadie la usa. La primera visita puede tardar cerca de un minuto mientras se enciende.

---

## Integrantes del Equipo 2

* **Josué David Fatule Escalona** — Backend (FastAPI), conexión a Neon y despliegue en Render
* **Miguel Angel Maldonado Leal** — Frontend (React + Vite)
* **Johan Andres Mur Garrido** — Base de datos, consultas SQL de reportes y QA

---

## Tabla asignada y reto

* **Tabla principal del CRUD:** `vetcare.appointments`
* **Listado con `JOIN`:** muestra la mascota (`pets`), el dueño (`clients`) y el veterinario (`veterinarians`) de cada cita.
* **Reto implementado:** cambio controlado de estado. Solo una cita `'Programada'` puede pasar a `'Completada'` o `'Cancelada'` (`WHERE id = %s AND status = 'Programada'`).

---

## Stack tecnológico

| Capa | Tecnología |
|---|---|
| Base de datos | PostgreSQL 16 en **Neon** (esquema `vetcare`, usuario de mínimos privilegios `vetcare_app`) |
| Backend | Python 3.11+, FastAPI, Uvicorn, `psycopg`, `psycopg_pool`, `python-dotenv` |
| Frontend | React 19 + Vite 8 |
| Despliegue | Render (FastAPI sirve la API y también el frontend compilado) |

---

## Estructura del repositorio

```text
vetcare/
├── backend/
│   ├── app/
│   │   ├── main.py                  # Arranca FastAPI, abre/cierra el pool, /api/health y sirve el frontend
│   │   ├── core/
│   │   │   ├── config.py            # Lee DATABASE_URL del .env y define CORS
│   │   │   └── database.py          # Pool de conexiones a Neon (patrón Singleton)
│   │   ├── schemas/
│   │   │   └── appointment.py       # Validación de datos con Pydantic
│   │   ├── repositories/            # Todo el SQL escrito a mano
│   │   │   ├── appointment.py       # CRUD de citas y cambio de estado
│   │   │   ├── catalog.py           # Mascotas y veterinarios activos
│   │   │   └── report.py            # Los 5 reportes
│   │   ├── api/v1/
│   │   │   ├── router.py            # Junta las rutas bajo /api
│   │   │   └── endpoints/           # appointments.py, catalogs.py, reports.py
│   │   └── utils/
│   │       └── errors.py            # Traduce errores de PostgreSQL a mensajes en español
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.jsx                 # Arranque de React
│   │   ├── App.jsx                  # Menú y cambio de pantalla
│   │   ├── api/vetcareApi.js        # Una función por cada ruta del backend
│   │   ├── utils/format.js          # Formato de fechas y dinero
│   │   ├── screens/                 # Tablero de citas, formulario y reportes
│   │   └── index.css                # Estilo "Tablero de notas"
│   ├── package.json
│   └── vite.config.js               # Proxy de /api al backend en desarrollo
├── sql/
│   ├── crud.sql                     # Consultas SQL del CRUD documentadas
│   └── reportes.sql                 # Consultas SQL de los reportes documentadas
├── docs/
│   └── capturas/                    # Capturas de pantalla usadas en este README
├── build.sh                         # Script de compilación para Render
├── .env.example                     # Plantilla de variables de entorno (sin credenciales)
└── README.md
```

---

## Cómo ejecutarlo en tu PC

**Requisitos:** Python 3.11+, Node.js 20+ y la cadena de conexión de Neon del usuario `vetcare_app`.

### 1. Backend (terminal 1, desde la carpeta raíz)

```bash
python -m venv backend/.venv
backend\.venv\Scripts\activate          # en Mac/Linux: source backend/.venv/bin/activate
pip install -r backend/requirements.txt
copy .env.example backend\.env           # en Mac/Linux: cp .env.example backend/.env
```

Abre `backend/.env` y reemplaza el texto `"La clave de acceso"` por la cadena de conexión de Neon. Después enciende el servidor:

```bash
uvicorn app.main:app --app-dir backend --reload --port 8000
```

* API: http://localhost:8000/api/health
* Documentación (Swagger): http://localhost:8000/docs

### 2. Frontend (terminal 2)

```bash
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173. Vite reenvía todo lo que empieza con `/api` al backend del puerto 8000.

> El archivo `.env` **nunca** se sube a GitHub (está en `.gitignore`).

---

## Endpoints de la API

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/api/appointments?q=&status=` | Lista las citas (búsqueda y filtro por estado opcionales) |
| GET | `/api/appointments/{id}` | Una cita |
| POST | `/api/appointments` | Crea una cita (nace como `'Programada'`) |
| PUT | `/api/appointments/{id}` | Edita una cita (sin cambiar el estado) |
| PATCH | `/api/appointments/{id}/status` | Cambia a `'Completada'` o `'Cancelada'` (solo si está `'Programada'`) |
| DELETE | `/api/appointments/{id}` | Elimina una cita (no se puede si tiene servicios facturados) |
| GET | `/api/catalogs/pets` | Mascotas activas para el formulario |
| GET | `/api/catalogs/veterinarians` | Veterinarios activos para el formulario |
| GET | `/api/reports/...` | Los 5 reportes (ver tabla abajo) |
| GET | `/api/health` | Comprueba que Neon responde |

---

## Reportes

| # | Ruta | Técnica SQL | Qué muestra |
|---|---|---|---|
| 1 | `/api/reports/appointments-detail` | `JOIN` de varias tablas | Las 30 citas más recientes con mascota, especie, dueño, veterinario y especialidad |
| 2 | `/api/reports/pets-without-appointments` | `LEFT JOIN` + `IS NULL` | Mascotas que nunca han tenido una cita |
| 3 | `/api/reports/appointments-by-veterinarian` | `GROUP BY` + agregaciones | Citas por estado y total facturado de cada veterinario |
| 4 | `/api/reports/frequent-clients` | `GROUP BY` + `HAVING` | Clientes con más de 3 citas completadas |
| 5 | `/api/reports/high-value-appointments` | Subconsulta (extra) | Citas que costaron más que el promedio |

---

## Seguridad

* **Sin ORM:** todo el SQL está escrito a mano.
* **Consultas parametrizadas:** los datos del usuario van con `%s` y nunca se pegan dentro del SQL (evita inyección SQL).
* **Mínimo privilegio:** el backend usa `vetcare_app`, que puede leer y modificar filas pero no puede crear ni borrar tablas.
* **Credenciales fuera del repositorio:** `DATABASE_URL` solo vive en `backend/.env` (local) y en las variables de entorno de Render.

---

## Despliegue en Render

* **Build Command:** `bash build.sh` (instala el backend y compila el frontend)
* **Start Command:** `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT`
* **Variable de entorno:** `DATABASE_URL` con la cadena de conexión de `vetcare_app`

---

## Capturas

### Tablero de citas

Cada cita es una nota adhesiva: amarilla si está `'Programada'`, lila si está `'Completada'` y rosada si está `'Cancelada'`. Tiene buscador, filtro por estado y páginas de 11 citas.

![Tablero de citas](docs/capturas/tablero.png)

### Formulario para crear o editar una cita

Las listas de mascotas y veterinarios vienen del backend. Si falta un dato, el error aparece debajo del campo.

![Formulario de cita](docs/capturas/formulario.png)

### Reportes

Los 5 reportes SQL se muestran como tablas dentro de notas.

![Reportes](docs/capturas/reportes.png)
