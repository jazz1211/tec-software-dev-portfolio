"""Menú principal del sistema de matchmaking inspirado en Naruto."""

from datos_csv import cargar_datos, validar_relaciones
from modulo1_cola import menu_modulo1
from modulo2_busquedas import menu_modulo2
from modulo3_arbol import menu_modulo3
from modulo4_rendimiento import menu_modulo4
from utilidades.colores import AZUL, VERDE, titulo

OPCIONES_MENU = (
    ("1", "Cola de prioridad"),
    ("2", "Historial y búsquedas"),
    ("3", "Árbol de habilidades"),
    ("4", "Laboratorio de rendimiento"),
    ("0", "Salir"),
)

def _cargar_y_validar():
    """Carga los CSV de "datos/" y valida sus relaciones.

    Returns:
        Tupla "(jugadores, partidas, habilidades)", o None si no se pudieron
        cargar o si las relaciones son inválidas (el motivo se imprime).
    """
    try:
        jugadores, partidas, habilidades = cargar_datos(carpeta="datos")
        validacion = validar_relaciones(jugadores, partidas, habilidades)
    except (OSError, ValueError, KeyError) as error:
        print(f"No se pudieron cargar o validar los datos: {error}")
        return None

    if not validacion["valido"]:
        print("Los CSV tienen relaciones inválidas:")
        for detalle in validacion["detalles"]:
            print(f"  - {detalle}")
        return None

    return jugadores, partidas, habilidades


def main():
    """Carga los datos y ejecuta el menú principal hasta que se elija salir."""
    datos = _cargar_y_validar()
    if datos is None:
        return

    jugadores, partidas, habilidades = datos
    print(
        f"Datos cargados: {len(jugadores)} jugadores, "
        f"{len(partidas)} partidas y {len(habilidades)} habilidades."
    )

    # Las asignaciones permanecen en memoria durante esta ejecución.
    asignaciones = []

    while True:
        print(titulo("\n=== SISTEMA DE MATCHMAKING: NARUTO ===", AZUL))
        for codigo, descripcion in OPCIONES_MENU:
            print(f"{titulo(codigo + '.', VERDE)} {descripcion}")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            asignaciones = menu_modulo1(
                jugadores, partidas, habilidades, asignaciones
            )
        elif opcion == "2":
            menu_modulo2(
                jugadores, partidas, habilidades, asignaciones=asignaciones
            )
        elif opcion == "3":
            menu_modulo3(habilidades)
        elif opcion == "4":
            menu_modulo4(jugadores, partidas)
        elif opcion == "0":
            print("Programa finalizado.")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()