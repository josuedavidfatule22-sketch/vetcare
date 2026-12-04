    # VetCare — Sistema de Gestión de Citas Veterinarias (Equipo 2)

Aplicación web de tres capas para la gestión de citas médicas y reportes operativos de la clínica veterinaria **VetCare**, desarrollada con **FastAPI**, **React + Vite** y **PostgreSQL 16 (Neon)** utilizando SQL escrito a mano y parametrizado (sin ORM).

---

## Integrantes del Equipo 2

* **Josué David Fatule Escalona** — Backend (FastAPI), conexión a Neon y despliegue en Render
* **Miguel Angel Maldonado Leal** — Frontend (React + Vite)
* **Johan Andres Mur Garrido** — Base de datos, consultas SQL de reportes y QA

---

## Tabla Asignada y Alcance Técnico

* **Tabla principal del CRUD:** `vetcare.appointments`
* **Información mostrada en el listado (`JOIN`):** Mascota (`pets`), propietario (`clients`) y veterinario (`veterinarians`).
* **Reto particular implementado:** Transición controlada de estado (`PATCH /api/appointments/{id}/status`). Por regla de negocio, únicamente las citas en estado `'Programada'` pueden pasar a `'Completada'` o `'Cancelada'` (`WHERE id = %s AND status = 'Programada'`).
* **URL en producción (Render):** `https://tu-app.onrender.com` *(completar al desplegar)*

---

## Stack Tecnológico

* **Base de datos:** PostgreSQL 16 en **Neon** (esquema `vetcare`, conexión exclusiva mediante el rol de mínimos privilegios `vetcare_app`).
* **Backend:** Python 3.11+, FastAPI, Uvicorn, `psycopg[binary]`, `psycopg_pool` y `python-dotenv`.
* **Frontend:** React + Vite.

---

## Estructura del Repositorio

```text
vetcare/
├── backend/
│   ├── app/
│   │   ├── main.py              # Configuración de FastAPI, rutas API y servido del frontend
│   │   ├── db.py                # Pool de conexiones psycopg con DATABASE_URL
│   │   ├── schemas.py           # Validación de entradas con Pydantic
│   │   ├── errors.py            # Traducción de errores PostgreSQL (23503, 23514, 23502)
│   │   └── routers/
│   │       ├── appointments.py  # CRUD completo + cambio de estado de citas
│   │       ├── catalogs.py      # Catálogos dinámicos de mascotas y veterinarios
│   │       └── reports.py       # Consultas de reportes de negocio
│   └── requirements.txt
├── frontend/                    # Aplicación cliente en React + Vite
├── sql/
│   ├── crud.sql                 # Consultas SQL del CRUD documentadas
│   └── reportes.sql             # 4 consultas obligatorias + 1 reporte extra con subconsulta
├── build.sh                     # Script de compilación para Render
├── .env.example                 # Plantilla de variables de entorno (sin credenciales)
└── README.md