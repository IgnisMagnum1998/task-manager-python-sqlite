"""
main.py
--------
Gestor de Tareas por consola.

Interfaz de texto que consume la capa database.py (SQLite).
Ejecutar con:  python main.py
"""

from datetime import datetime
import database as db

PRIORIDADES = ("baja", "media", "alta")


# ---------------------------------------------------------------
# Utilidades de entrada / validación
# ---------------------------------------------------------------

def pedir_texto(mensaje: str, obligatorio: bool = True) -> str:
    while True:
        valor = input(mensaje).strip()
        if valor or not obligatorio:
            return valor
        print("  ⚠️  Este campo no puede estar vacío.")


def pedir_entero(mensaje: str) -> int | None:
    valor = input(mensaje).strip()
    if not valor:
        return None
    try:
        return int(valor)
    except ValueError:
        print("  ⚠️  Debes introducir un número.")
        return pedir_entero(mensaje)


def pedir_prioridad() -> str:
    while True:
        valor = input(f"Prioridad ({'/'.join(PRIORIDADES)}) [media]: ").strip().lower()
        if not valor:
            return "media"
        if valor in PRIORIDADES:
            return valor
        print(f"  ⚠️  Opciones válidas: {', '.join(PRIORIDADES)}")


def pedir_fecha_opcional(mensaje: str) -> str | None:
    while True:
        valor = input(mensaje).strip()
        if not valor:
            return None
        try:
            datetime.strptime(valor, "%Y-%m-%d")
            return valor
        except ValueError:
            print("  ⚠️  Formato de fecha inválido. Usa AAAA-MM-DD (ej: 2026-09-15).")


def elegir_categoria() -> int | None:
    categorias = db.listar_categorias()
    if not categorias:
        print("  (No hay categorías todavía)")
        return None

    print("\nCategorías disponibles:")
    print("  0. Sin categoría")
    for c in categorias:
        print(f"  {c['id_categoria']}. {c['nombre']}")

    ids_validos = {c["id_categoria"] for c in categorias}
    while True:
        opcion = pedir_entero("Elige el número de categoría (Enter = sin categoría): ")
        if opcion is None or opcion == 0:
            return None
        if opcion in ids_validos:
            return opcion
        print("  ⚠️  Esa categoría no existe.")


# ---------------------------------------------------------------
# Acciones del menú
# ---------------------------------------------------------------

def accion_crear_tarea():
    print("\n--- Nueva tarea ---")
    titulo = pedir_texto("Título: ")
    descripcion = pedir_texto("Descripción (opcional): ", obligatorio=False)
    id_categoria = elegir_categoria()
    prioridad = pedir_prioridad()
    fecha_limite = pedir_fecha_opcional("Fecha límite AAAA-MM-DD (opcional): ")

    db.crear_tarea(titulo, descripcion, id_categoria, prioridad, fecha_limite)
    print("✅ Tarea creada correctamente.")


def _formatear_tarea(t) -> str:
    estado = "✅" if t["completada"] else "⬜"
    prioridad_icono = {"alta": "🔴", "media": "🟡", "baja": "🟢"}[t["prioridad"]]
    categoria = t["categoria"] or "Sin categoría"
    fecha = t["fecha_limite"] or "sin fecha límite"
    return (f"{estado} [{t['id_tarea']}] {prioridad_icono} {t['titulo']}"
            f"  · {categoria} · vence: {fecha}")


def accion_listar_tareas(solo_pendientes: bool = False):
    tareas = db.listar_tareas(solo_pendientes=solo_pendientes)
    titulo = "Tareas pendientes" if solo_pendientes else "Todas las tareas"
    print(f"\n--- {titulo} ({len(tareas)}) ---")

    if not tareas:
        print("  No hay tareas para mostrar.")
        return

    for t in tareas:
        print(" " + _formatear_tarea(t))
        if t["descripcion"]:
            print(f"      ↳ {t['descripcion']}")


def accion_ver_detalle():
    id_tarea = pedir_entero("ID de la tarea: ")
    if id_tarea is None:
        return
    t = db.obtener_tarea(id_tarea)
    if not t:
        print("  ⚠️  No existe ninguna tarea con ese ID.")
        return

    print("\n--- Detalle de la tarea ---")
    for campo in t.keys():
        print(f"  {campo}: {t[campo]}")


def accion_editar_tarea():
    id_tarea = pedir_entero("ID de la tarea a editar: ")
    if id_tarea is None:
        return
    t = db.obtener_tarea(id_tarea)
    if not t:
        print("  ⚠️  No existe ninguna tarea con ese ID.")
        return

    print("(Pulsa Enter para mantener el valor actual)")
    nuevo_titulo = input(f"Título [{t['titulo']}]: ").strip() or t["titulo"]
    nueva_desc = input(f"Descripción [{t['descripcion'] or ''}]: ").strip() or t["descripcion"]

    cambiar_cat = input("¿Cambiar categoría? (s/N): ").strip().lower()
    id_categoria = elegir_categoria() if cambiar_cat == "s" else t["id_categoria"]

    nueva_prioridad = input(f"Prioridad [{t['prioridad']}] ({'/'.join(PRIORIDADES)}): ").strip().lower()
    nueva_prioridad = nueva_prioridad if nueva_prioridad in PRIORIDADES else t["prioridad"]

    nueva_fecha = input(f"Fecha límite [{t['fecha_limite'] or 'ninguna'}] (AAAA-MM-DD): ").strip()
    nueva_fecha = nueva_fecha or t["fecha_limite"]

    db.actualizar_tarea(id_tarea, nuevo_titulo, nueva_desc, id_categoria, nueva_prioridad, nueva_fecha)
    print("✅ Tarea actualizada.")


def accion_completar_tarea():
    id_tarea = pedir_entero("ID de la tarea a marcar como completada: ")
    if id_tarea is None:
        return
    if not db.obtener_tarea(id_tarea):
        print("  ⚠️  No existe ninguna tarea con ese ID.")
        return
    db.marcar_completada(id_tarea, True)
    print("✅ Tarea marcada como completada.")


def accion_eliminar_tarea():
    id_tarea = pedir_entero("ID de la tarea a eliminar: ")
    if id_tarea is None:
        return
    if not db.obtener_tarea(id_tarea):
        print("  ⚠️  No existe ninguna tarea con ese ID.")
        return
    confirmar = input("¿Seguro que quieres eliminarla? (s/N): ").strip().lower()
    if confirmar == "s":
        db.eliminar_tarea(id_tarea)
        print("🗑️  Tarea eliminada.")
    else:
        print("Cancelado.")


def accion_nueva_categoria():
    nombre = pedir_texto("Nombre de la nueva categoría: ")
    db.crear_categoria(nombre)
    print("✅ Categoría creada (o ya existía).")


def accion_estadisticas():
    totales, por_categoria = db.obtener_estadisticas()
    total = totales["total"] or 0
    completadas = totales["completadas"] or 0
    pendientes = totales["pendientes"] or 0

    print("\n--- Estadísticas ---")
    print(f"  Total de tareas:   {total}")
    print(f"  Completadas:       {completadas}")
    print(f"  Pendientes:        {pendientes}")

    print("\n  Tareas por categoría:")
    for fila in por_categoria:
        print(f"    - {fila['categoria']}: {fila['num_tareas']}")


# ---------------------------------------------------------------
# Menú principal
# ---------------------------------------------------------------

MENU = """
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
"""

ACCIONES = {
    "1": accion_crear_tarea,
    "2": lambda: accion_listar_tareas(solo_pendientes=False),
    "3": lambda: accion_listar_tareas(solo_pendientes=True),
    "4": accion_ver_detalle,
    "5": accion_editar_tarea,
    "6": accion_completar_tarea,
    "7": accion_eliminar_tarea,
    "8": accion_nueva_categoria,
    "9": accion_estadisticas,
}


def main():
    db.crear_esquema()

    while True:
        print(MENU)
        try:
            opcion = input("Elige una opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n¡Hasta luego! 👋")
            break

        if opcion == "0":
            print("¡Hasta luego! 👋")
            break

        accion = ACCIONES.get(opcion)
        if accion:
            try:
                accion()
            except (EOFError, KeyboardInterrupt):
                print("\n¡Hasta luego! 👋")
                break
            except Exception as e:
                print(f"  ⚠️  Ha ocurrido un error: {e}")
        else:
            print("  ⚠️  Opción no válida.")


if __name__ == "__main__":
    main()
