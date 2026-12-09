"""Herramientas para medir tiempo y memoria por separado."""

import time
import tracemalloc
from statistics import median


def medir_tiempo(funcion, *args, **kwargs):
    """Ejecuta una función y devuelve su resultado y duración en segundos."""
    inicio = time.perf_counter()
    resultado = funcion(*args, **kwargs)
    duracion = time.perf_counter() - inicio

    return resultado, duracion


def medir_tiempo_repetido(funcion, *args, repeticiones=3, **kwargs):
    """
    Devuelve el resultado de la última ejecución y la mediana de los tiempos.

    Las ejecuciones deben ser equivalentes. No usar directamente con
    operaciones que modifican los mismos datos en cada repetición.
    """
    if type(repeticiones) is not int or repeticiones < 1:
        raise ValueError("Las repeticiones deben ser un entero positivo.")

    tiempos = []

    for numero in range(repeticiones):
        resultado, duracion = medir_tiempo(funcion, *args, **kwargs)
        tiempos.append(duracion)

        # Libera los resultados intermedios antes de la siguiente ejecución.
        if numero < repeticiones - 1:
            del resultado

    return resultado, median(tiempos)


def medir_memoria(funcion, *args, **kwargs):
    """
    Ejecuta una función y devuelve su resultado y memoria pico en KB.

    El pico corresponde a asignaciones de Python rastreadas durante esta
    ejecución. No representa la memoria total del proceso ni incluye
    estructuras creadas antes de iniciar la medición.
    """
    if tracemalloc.is_tracing():
        raise RuntimeError("No se permiten mediciones de memoria anidadas.")

    tracemalloc.start()

    try:
        resultado = funcion(*args, **kwargs)
        _, pico_bytes = tracemalloc.get_traced_memory()
        return resultado, pico_bytes / 1024
    finally:
        tracemalloc.stop()


def medir_memoria_pico(funcion, *args, **kwargs):
    """Devuelve solo la memoria pico en KB y descarta el resultado.

    Equivale a "medir_memoria", pero el resultado se libera al volver, de
    modo que no ocupa memoria durante las mediciones de tiempo posteriores.
    """
    _, memoria_kb = medir_memoria(funcion, *args, **kwargs)
    return memoria_kb


def mostrar_metricas(tiempo_seg, memoria_kb):
    """Muestra el tiempo y la memoria medidos por separado."""
    print(
        f"Tiempo: {tiempo_seg:.6f} segundos"
        f"\nMemoria pico: {memoria_kb:.2f} KB"
    )
