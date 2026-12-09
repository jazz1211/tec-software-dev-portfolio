"""
Módulo 1: Cola de prioridad y asignación de partidas.
Proyecto PDP2: Sistema de Emparejamiento (Naruto).
Autor: Armando
"""

import random
import time
import tracemalloc
from collections import deque
from datetime import datetime

from utilidades.colores import AZUL, VERDE, titulo

ORDEN_PRIORIDAD = {
    "premium": 1,
    "competitivo": 2,
    "estandar": 3
}

class ColaPrioridad:
    """
    Cola de prioridad implementada con tres colas FIFO (deque):
    1. premium -> 2. competitivo -> 3. estandar.
    """

    def __init__(self):
        self.colas = {
            "premium": deque(),
            "competitivo": deque(),
            "estandar": deque()
        }

    def encolar(self, jugador):
        prioridad = jugador.get("prioridad", "estandar").lower()
        if prioridad not in self.colas:
            prioridad = "estandar"
        self.colas[prioridad].append(jugador)

    def cargar_desde_lista(self, jugadores):
        for jugador in jugadores:
            self.encolar(jugador)

    def desencolar(self):
        for nivel in ("premium", "competitivo", "estandar"):
            if self.colas[nivel]:
                return self.colas[nivel].popleft()
        return None

    def esta_vacia(self):
        return self.tamano() == 0

    def tamano(self):
        return (
            len(self.colas["premium"])
            + len(self.colas["competitivo"])
            + len(self.colas["estandar"])
        )

    def resumen_espera(self):
        return {
            "premium": len(self.colas["premium"]),
            "competitivo": len(self.colas["competitivo"]),
            "estandar": len(self.colas["estandar"]),
            "total": self.tamano()
        }

    def ver_proximos(self, limite=15):
        proximos = []
        for nivel in ("premium", "competitivo", "estandar"):
            for jugador in self.colas[nivel]:
                proximos.append(jugador)
                if len(proximos) >= limite:
                    return proximos
        return proximos

def asignar_siguiente_jugador(cola, partidas, habilidades, asignaciones, dificultad=None):
    """Registra una nueva asignacion en 'asignaciones' sin sobrescribir 'partidas'."""
    jugador = cola.desencolar()
    if jugador is None:
        return None

    nuevo_numero = len(partidas) + len(asignaciones) + 1
    id_partida = f"PAR-ASG-{nuevo_numero:06d}"
    habilidad = random.choice(habilidades) if habilidades else {"codigo_habilidad": "HAB-001"}
    dif = dificultad if dificultad in (1, 2, 3) else random.randint(1, 3)

    nueva_asignacion = {
        "id_partida": id_partida,
        "id_jugador": jugador["id_jugador"],
        "nickname": jugador["nickname"],
        "prioridad": jugador["prioridad"],
        "aldea": jugador["aldea"],
        "fecha": datetime.now().strftime("%Y-%m-%d"),
        "codigo_habilidad": habilidad["codigo_habilidad"],
        "dificultad": dif
    }
    asignaciones.append(nueva_asignacion)
    return nueva_asignacion

def comparar_ordenados_vs_desordenados(jugadores):
    """Compara tiempo y memoria entre datos desordenados y preordenados."""
    # Escenario A: Datos desordenados
    tracemalloc.start()
    inicio_des = time.perf_counter()

    cola_des = ColaPrioridad()
    cola_des.cargar_desde_lista(jugadores)
    atendidos_des = 0
    while not cola_des.esta_vacia():
        cola_des.desencolar()
        atendidos_des += 1

    tiempo_des = time.perf_counter() - inicio_des
    _, pico_des = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Escenario B: Datos preordenados
    tracemalloc.start()
    inicio_ord = time.perf_counter()

    jugadores_ordenados = sorted(
        jugadores,
        key=lambda j: (ORDEN_PRIORIDAD.get(j["prioridad"], 3), j["fecha_registro"])
    )
    cola_ord = ColaPrioridad()
    cola_ord.cargar_desde_lista(jugadores_ordenados)
    atendidos_ord = 0
    while not cola_ord.esta_vacia():
        cola_ord.desencolar()
        atendidos_ord += 1

    tiempo_ord = time.perf_counter() - inicio_ord
    _, pico_ord = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "cantidad": len(jugadores),
        "desordenados": {
            "atendidos": atendidos_des,
            "tiempo_seg": tiempo_des,
            "memoria_kb": pico_des / 1024
        },
        "ordenados": {
            "atendidos": atendidos_ord,
            "tiempo_seg": tiempo_ord,
            "memoria_kb": pico_ord / 1024
        }
    }

def menu_modulo1(jugadores, partidas, habilidades, asignaciones=None):
    """Submenú interactivo del Módulo 1."""
    if asignaciones is None:
        asignaciones = []

    cola = ColaPrioridad()
    cola.cargar_desde_lista(jugadores)

    while True:
        print(titulo("\n=== MODULO 1: COLA DE PRIORIDAD Y EMPAREJAMIENTO ===", AZUL))
        print(f"{titulo('1.', VERDE)} Ver resumen y proximos jugadores en espera")
        print(f"{titulo('2.', VERDE)} Asignar siguiente jugador a una partida")
        print(f"{titulo('3.', VERDE)} Asignar lote de jugadores (ej. 5 jugadores)")
        print(f"{titulo('4.', VERDE)} Ver asignaciones registradas en esta sesion")
        print(
            f"{titulo('5.', VERDE)} "
            "Comparar rendimiento: datos desordenados vs. ordenados"
        )
        print(f"{titulo('6.', VERDE)} Volver al menu principal")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            res = cola.resumen_espera()
            print(f"\nEn espera -> Premium: {res['premium']} | "
                  f"Competitivo: {res['competitivo']} | "
                  f"Estandar: {res['estandar']} | Total: {res['total']}")
            print("\nProximos 10 jugadores a atender:")
            for idx, j in enumerate(cola.ver_proximos(10), start=1):
                print(f"  {idx}. [{j['prioridad'].upper()}] {j['id_jugador']} - "
                      f"{j['nickname']} (Aldea: {j['aldea']})")

        elif opcion == "2":
            asig = asignar_siguiente_jugador(cola, partidas, habilidades, asignaciones)
            if asig:
                print(f"\nAsignacion registrada: {asig['id_partida']} -> "
                      f"{asig['nickname']} ({asig['id_jugador']}, {asig['prioridad']}) | "
                      f"Tecnica: {asig['codigo_habilidad']} | Dif: {asig['dificultad']}")
            else:
                print("\nLa cola de espera esta vacia.")

        elif opcion == "3":
            texto = input("Cuantos jugadores desea asignar?: ").strip()
            if texto.isdigit() and int(texto) > 0:
                cantidad = int(texto)
                creadas = 0
                for _ in range(cantidad):
                    asig = asignar_siguiente_jugador(cola, partidas, habilidades, asignaciones)
                    if asig is None:
                        break
                    creadas += 1
                print(f"\nSe registraron {creadas} asignaciones nuevas.")
            else:
                print("\nIngrese un numero entero positivo.")

        elif opcion == "4":
            if not asignaciones:
                print("\nAun no hay asignaciones registradas en esta sesion.")
            else:
                print(f"\nTotal asignaciones registradas: {len(asignaciones)}")
                for a in asignaciones[-15:]:
                    print(f"  {a['id_partida']} | {a['id_jugador']} ({a['nickname']}) | "
                          f"{a['prioridad']} | {a['codigo_habilidad']} | Dif {a['dificultad']}")

        elif opcion == "5":
            print("\nEjecutando comparativa de tiempo y memoria...")
            res = comparar_ordenados_vs_desordenados(jugadores)
            print(f"\nRegistros evaluados: {res['cantidad']}")
            print(f"  Desordenados -> Tiempo: {res['desordenados']['tiempo_seg']:.6f} s | "
                  f"Memoria pico: {res['desordenados']['memoria_kb']:.2f} KB")
            print(f"  Ordenados    -> Tiempo: {res['ordenados']['tiempo_seg']:.6f} s | "
                  f"Memoria pico: {res['ordenados']['memoria_kb']:.2f} KB")

        elif opcion == "6":
            return asignaciones
        else:
            print("\nOpcion no valida. Intente de nuevo.")