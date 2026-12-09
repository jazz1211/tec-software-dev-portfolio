"""Prueba de generación, validación y rendimiento de la cola."""
from tempfile import TemporaryDirectory

from datos_csv import cargar_datos, generar_csv, validar_relaciones
from modulo1_cola import comparar_ordenados_vs_desordenados

TAMANOS = (500, 5000, 50000, 200000)

def prueba_escalabilidad():
    """Genera datos de distintos tamaños y compara la cola con y sin orden."""
    print("\n=== PRUEBA DE ESCALABILIDAD ===")

    for cantidad in TAMANOS:
        print(f"\nProcesando {cantidad} jugadores y partidas...")

        # Los CSV se generan en una carpeta temporal, sin tocar datos/.
        with TemporaryDirectory(prefix="pdp2_escalabilidad_") as carpeta:
            generacion = generar_csv(
                cantidad_jugadores=cantidad,
                cantidad_partidas=cantidad,
                carpeta=carpeta,
            )
            jugadores, partidas, habilidades = cargar_datos(carpeta=carpeta)
            validacion = validar_relaciones(jugadores, partidas, habilidades)

            print(
                f"Generación: {generacion['tiempo_seg']:.4f} s"
                f" | {generacion['memoria_kb']:.1f} KB"
                f"\nRelaciones válidas: {validacion['valido']}"
                f" | Errores de jugador: {validacion['errores_jugador']}"
                f" | Errores de habilidad: {validacion['errores_habilidad']}"
            )

            if not validacion["valido"]:
                print("Se omite la comparación porque hay relaciones inválidas.")
                continue

            comparacion = comparar_ordenados_vs_desordenados(jugadores)

            for nombre in ("desordenados", "ordenados"):
                resultado = comparacion[nombre]
                print(
                    f"Cola con datos {nombre}:"
                    f" {resultado['tiempo_seg']:.4f} s"
                    f" | {resultado['memoria_kb']:.1f} KB"
                    f" | Atendidos: {resultado['atendidos']}"
                )


if __name__ == "__main__":
    prueba_escalabilidad()
