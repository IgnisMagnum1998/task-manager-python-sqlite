"""
database.py
-------------
Capa de acceso a datos del Gestor de Tareas.

Contiene la creación del esquema (tablas 'categorias' y 'tareas') y
todas las funciones CRUD, usando siempre consultas parametrizadas
(placeholders '?') para evitar inyección SQL.
"""

import sqlite3
from contextlib import contextmanager

DB_NAME = "tareas.db"


@contextmanager
def get_connection():
    """Context manager que abre la conexión, activa claves foráneas
    y garantiza que siempre se cierre correctamente."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row  # permite acceder a columnas por nombre
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def crear_esquema():
    """Crea las tablas si no existen todavía."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tareas (
                id_tarea INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT,
                id_categoria INTEGER,
                prioridad TEXT NOT NULL DEFAULT 'media'
                    CHECK (prioridad IN ('baja', 'media', 'alta')),
                fecha_limite TEXT,
                completada INTEGER NOT NULL DEFAULT 0,
                fecha_creacion TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria)
                    ON DELETE SET NULL
            )
        """)
        # Categorías por defecto para que la app no empiece vacía de opciones
        categorias_defecto = ["Trabajo", "Estudio", "Personal"]
        for nombre in categorias_defecto:
            conn.execute(
                "INSERT OR IGNORE INTO categorias (nombre) VALUES (?)",
                (nombre,)
            )


# ---------------------------------------------------------------
# CATEGORÍAS
# ---------------------------------------------------------------

def listar_categorias():
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM categorias ORDER BY nombre")
        return cur.fetchall()


def crear_categoria(nombre: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO categorias (nombre) VALUES (?)",
            (nombre.strip(),)
        )


# ---------------------------------------------------------------
# TAREAS (CRUD)
# ---------------------------------------------------------------

def crear_tarea(titulo: str, descripcion: str, id_categoria: int | None,
                 prioridad: str, fecha_limite: str | None):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO tareas (titulo, descripcion, id_categoria, prioridad, fecha_limite)
               VALUES (?, ?, ?, ?, ?)""",
            (titulo.strip(), descripcion.strip(), id_categoria, prioridad, fecha_limite)
        )


def listar_tareas(solo_pendientes: bool = False, id_categoria: int | None = None):
    """Devuelve las tareas con el nombre de su categoría (JOIN),
    opcionalmente filtradas por estado o categoría."""
    query = """
        SELECT t.id_tarea, t.titulo, t.descripcion, t.prioridad,
               t.fecha_limite, t.completada, t.fecha_creacion,
               c.nombre AS categoria
        FROM tareas t
        LEFT JOIN categorias c ON t.id_categoria = c.id_categoria
        WHERE 1 = 1
    """
    params = []

    if solo_pendientes:
        query += " AND t.completada = 0"
    if id_categoria is not None:
        query += " AND t.id_categoria = ?"
        params.append(id_categoria)

    query += """ ORDER BY t.completada ASC,
                 CASE t.prioridad WHEN 'alta' THEN 1 WHEN 'media' THEN 2 ELSE 3 END,
                 t.fecha_limite IS NULL, t.fecha_limite ASC"""

    with get_connection() as conn:
        cur = conn.execute(query, params)
        return cur.fetchall()


def obtener_tarea(id_tarea: int):
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM tareas WHERE id_tarea = ?", (id_tarea,))
        return cur.fetchone()


def actualizar_tarea(id_tarea: int, titulo: str, descripcion: str,
                       id_categoria: int | None, prioridad: str, fecha_limite: str | None):
    with get_connection() as conn:
        conn.execute(
            """UPDATE tareas
               SET titulo = ?, descripcion = ?, id_categoria = ?,
                   prioridad = ?, fecha_limite = ?
               WHERE id_tarea = ?""",
            (titulo.strip(), descripcion.strip(), id_categoria, prioridad, fecha_limite, id_tarea)
        )


def marcar_completada(id_tarea: int, completada: bool = True):
    with get_connection() as conn:
        conn.execute(
            "UPDATE tareas SET completada = ? WHERE id_tarea = ?",
            (1 if completada else 0, id_tarea)
        )


def eliminar_tarea(id_tarea: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM tareas WHERE id_tarea = ?", (id_tarea,))


# ---------------------------------------------------------------
# ESTADÍSTICAS (agregaciones SQL)
# ---------------------------------------------------------------

def obtener_estadisticas():
    """Devuelve un resumen: totales por estado y nº de tareas por categoría."""
    with get_connection() as conn:
        totales = conn.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN completada = 1 THEN 1 ELSE 0 END) AS completadas,
                SUM(CASE WHEN completada = 0 THEN 1 ELSE 0 END) AS pendientes
            FROM tareas
        """).fetchone()

        por_categoria = conn.execute("""
            SELECT c.nombre AS categoria, COUNT(t.id_tarea) AS num_tareas
            FROM categorias c
            LEFT JOIN tareas t ON t.id_categoria = c.id_categoria
            GROUP BY c.id_categoria
            ORDER BY num_tareas DESC
        """).fetchall()

        return totales, por_categoria
