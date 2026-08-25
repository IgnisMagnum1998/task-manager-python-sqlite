# 📋 Gestor de Tareas — Python + SQLite

Aplicación de consola para gestionar tareas, con persistencia real en una base de datos **SQLite** (no en memoria ni en un fichero de texto). Pensada como proyecto de portafolio para demostrar manejo de **Python + SQL**: esquema relacional, consultas parametrizadas, JOIN y agregaciones.

## Características

- ✅ **CRUD completo de tareas**: crear, listar, ver detalle, editar, marcar como completada, eliminar.
- 🗂️ **Categorías** en tabla aparte, relacionadas con las tareas mediante clave foránea (`FOREIGN KEY ... ON DELETE SET NULL`).
- 🔍 **Filtros**: ver solo pendientes, o filtrar por categoría.
- 📊 **Estadísticas**: totales por estado y nº de tareas por categoría, calculadas con `COUNT`, `SUM` y `GROUP BY` en SQL (no en Python).
- 🔒 **Consultas parametrizadas** (`?` placeholders) en todas las operaciones — sin concatenar strings, protegido contra inyección SQL.
- 🖥️ Interfaz de menú numerado, con validación de entradas (fechas, prioridades, IDs).

## Requisitos

Solo necesitas **Python 3.10+**. No hay dependencias externas: usa `sqlite3`, que viene incluido en la librería estándar.

## Cómo ejecutarlo

```bash
python main.py
```

La primera vez que se ejecuta, se crea automáticamente el fichero `tareas.db` con el esquema y tres categorías por defecto (Trabajo, Estudio, Personal).

## Estructura del proyecto

```
task-manager-py/
├── main.py         # Menú de consola / interfaz de usuario
├── database.py      # Esquema SQLite y funciones CRUD
├── tareas.db         # Se genera al ejecutar (no incluido en el repo)
└── README.md
```

## Esquema de la base de datos

```sql
CREATE TABLE categorias (
    id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE tareas (
    id_tarea INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descripcion TEXT,
    id_categoria INTEGER,
    prioridad TEXT NOT NULL DEFAULT 'media' CHECK (prioridad IN ('baja','media','alta')),
    fecha_limite TEXT,
    completada INTEGER NOT NULL DEFAULT 0,
    fecha_creacion TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria) ON DELETE SET NULL
);
```

## Ejemplo de uso

```
==============================
   📋 GESTOR DE TAREAS (SQLite)
==============================
1. Crear tarea
2. Listar todas las tareas
3. Listar solo pendientes
4. Ver detalle de una tarea
5. Editar tarea
6. Marcar tarea como completada
7. Eliminar tarea
8. Crear categoría
9. Ver estadísticas
0. Salir

Elige una opción: 1

--- Nueva tarea ---
Título: Entregar proyecto Python
...
✅ Tarea creada correctamente.
```

## Posibles mejoras futuras

- Exportar tareas a CSV o PDF.
- Convertir el menú de consola en una API REST (FastAPI/Flask) reutilizando `database.py` tal cual.
- Añadir tests automatizados con `pytest`.
- Recordatorios de tareas próximas a vencer.

---
Proyecto de práctica para demostrar Python + SQL (SQLite) sin frameworks externos.
