"""
Módulo 3: Árbol de Habilidades (BST ordenado por clase -> rama -> codigo).
Proyecto PDP2: Sistema de Emparejamiento (Naruto).
Autor: Armando
"""

import time
import tracemalloc

from utilidades.colores import AZUL, VERDE, titulo


class NodoHabilidad:
    """Nodo de un Arbol Binario de Busqueda (BST)."""

    def __init__(self, habilidad):
        self.habilidad = habilidad
        self.clave = (
            habilidad["clase"].lower(),
            habilidad["rama"].lower(),
            habilidad["codigo_habilidad"].lower()
        )
        self.izquierdo = None
        self.derecho = None


class ArbolHabilidades:
    """BST que organiza tecnicas por clase -> rama -> codigo_habilidad."""

    def __init__(self):
        self.raiz = None
        self.total_nodos = 0

    def insertar(self, habilidad):
        nuevo = NodoHabilidad(habilidad)
        if self.raiz is None:
            self.raiz = nuevo
            self.total_nodos += 1
            return

        actual = self.raiz
        while True:
            if nuevo.clave < actual.clave:
                if actual.izquierdo is None:
                    actual.izquierdo = nuevo
                    self.total_nodos += 1
                    return
                actual = actual.izquierdo
            elif nuevo.clave > actual.clave:
                if actual.derecho is None:
                    actual.derecho = nuevo
                    self.total_nodos += 1
                    return
                actual = actual.derecho
            else:
                actual.habilidad = habilidad
                return

    def preorden(self):
        resultado = []

        def _visitar(nodo):
            if nodo is not None:
                resultado.append(nodo.habilidad)
                _visitar(nodo.izquierdo)
                _visitar(nodo.derecho)

        _visitar(self.raiz)
        return resultado

    def inorden(self):
        resultado = []

        def _visitar(nodo):
            if nodo is not None:
                _visitar(nodo.izquierdo)
                resultado.append(nodo.habilidad)
                _visitar(nodo.derecho)

        _visitar(self.raiz)
        return resultado

    def posorden(self):
        resultado = []

        def _visitar(nodo):
            if nodo is not None:
                _visitar(nodo.izquierdo)
                _visitar(nodo.derecho)
                resultado.append(nodo.habilidad)

        _visitar(self.raiz)
        return resultado

    def buscar_por_codigo(self, codigo):
        objetivo = codigo.strip().lower()
        for hab in self.inorden():
            if hab["codigo_habilidad"].lower() == objetivo:
                return hab
        return None

    def buscar_por_nombre(self, texto):
        objetivo = texto.strip().lower()
        return [
            hab for hab in self.inorden()
            if objetivo in hab["tecnica"].lower()
        ]

    def habilidades_por_rama(self, rama):
        objetivo = rama.strip().lower()
        return [
            hab for hab in self.inorden()
            if hab["rama"].lower() == objetivo
        ]

    def obtener_jerarquia(self):
        jerarquia = {}
        for hab in self.inorden():
            clase = hab["clase"]
            rama = hab["rama"]
            if clase not in jerarquia:
                jerarquia[clase] = {}
            if rama not in jerarquia[clase]:
                jerarquia[clase][rama] = []
            jerarquia[clase][rama].append(hab)
        return jerarquia


def construir_arbol_con_metricas(habilidades):
    tracemalloc.start()
    inicio = time.perf_counter()

    arbol = ArbolHabilidades()
    for hab in habilidades:
        arbol.insertar(hab)

    tiempo_seg = time.perf_counter() - inicio
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    metricas = {
        "nodos": arbol.total_nodos,
        "tiempo_seg": tiempo_seg,
        "memoria_kb": pico_bytes / 1024
    }
    return arbol, metricas


def medir_recorridos(arbol):
    resultados = {}
    for nombre, metodo in (
        ("preorden", arbol.preorden),
        ("inorden", arbol.inorden),
        ("posorden", arbol.posorden)
    ):
        tracemalloc.start()
        inicio = time.perf_counter()
        lista = metodo()
        tiempo_seg = time.perf_counter() - inicio
        _, pico_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        resultados[nombre] = {
            "cantidad": len(lista),
            "tiempo_seg": tiempo_seg,
            "memoria_kb": pico_bytes / 1024,
            "datos": lista
        }
    return resultados


def _navegar_arbol(arbol):
    jerarquia = arbol.obtener_jerarquia()
    clases = list(jerarquia.keys())

    while True:
        print(titulo("\n--- NAVEGACION: CLASES DISPONIBLES ---", AZUL))
        for i, clase in enumerate(clases, start=1):
            print(f"  {titulo(f'{i}.', VERDE)} {clase}")
        print(f"  {titulo('0.', VERDE)} Volver")

        elec_c = input("Seleccione una clase: ").strip()
        if elec_c == "0":
            return
        if not elec_c.isdigit() or not (1 <= int(elec_c) <= len(clases)):
            print("Seleccion invalida.")
            continue

        clase_sel = clases[int(elec_c) - 1]
        ramas = list(jerarquia[clase_sel].keys())

        print(titulo(f"\n--- RAMAS DE {clase_sel.upper()} ---", AZUL))
        for j, rama in enumerate(ramas, start=1):
            print(f"  {titulo(f'{j}.', VERDE)} {rama}")
        print(f"  {titulo('0.', VERDE)} Volver")

        elec_r = input("Seleccione una rama: ").strip()
        if elec_r == "0":
            continue
        if not elec_r.isdigit() or not (1 <= int(elec_r) <= len(ramas)):
            print("Seleccion invalida.")
            continue

        rama_sel = ramas[int(elec_r) - 1]
        print(f"\n--- HABILIDADES EN {clase_sel} -> {rama_sel} ---")
        for h in jerarquia[clase_sel][rama_sel]:
            print(f"  [{h['codigo_habilidad']}] {h['tecnica']}")


def menu_modulo3(habilidades):
    arbol, metricas_cons = construir_arbol_con_metricas(habilidades)

    while True:
        print(titulo("\n=== MODULO 3: ARBOL DE HABILIDADES (BST) ===", AZUL))
        print(f"(Nodos: {metricas_cons['nodos']} | "
              f"Construccion: {metricas_cons['tiempo_seg']:.6f} s | "
              f"Memoria: {metricas_cons['memoria_kb']:.2f} KB)")
        print(f"{titulo('1.', VERDE)} Navegar arbol (Clase -> Rama -> Habilidad)")
        print(f"{titulo('2.', VERDE)} Buscar tecnica por codigo exacto")
        print(f"{titulo('3.', VERDE)} Buscar tecnica por nombre (parcial)")
        print(f"{titulo('4.', VERDE)} Mostrar todas las habilidades de una rama")
        print(
            f"{titulo('5.', VERDE)} "
            "Ejecutar recorridos (Preorden, Inorden, Posorden) y medir rendimiento"
        )
        print(f"{titulo('6.', VERDE)} Volver al menu principal")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            _navegar_arbol(arbol)

        elif opcion == "2":
            cod = input("Ingrese el codigo (ej. HAB-001): ").strip()
            hab = arbol.buscar_por_codigo(cod)
            if hab:
                print(f"\nEncontrada: [{hab['codigo_habilidad']}] {hab['tecnica']} "
                      f"({hab['clase']} -> {hab['rama']})")
            else:
                print("\nNo se encontro ninguna tecnica con ese codigo.")

        elif opcion == "3":
            txt = input("Ingrese parte del nombre (ej. Rasen): ").strip()
            res = arbol.buscar_por_nombre(txt)
            if res:
                print(f"\nCoincidencias ({len(res)}):")
                for h in res:
                    print(f"  [{h['codigo_habilidad']}] {h['tecnica']} ({h['clase']} -> {h['rama']})")
            else:
                print("\nNo se encontraron coincidencias.")

        elif opcion == "4":
            rama = input("Ingrese el nombre de la rama (ej. Fuego, Viento, Ocular): ").strip()
            res = arbol.habilidades_por_rama(rama)
            if res:
                print(f"\nHabilidades en la rama '{rama}' ({len(res)}):")
                for h in res:
                    print(f"  [{h['codigo_habilidad']}] {h['tecnica']} (Clase: {h['clase']})")
            else:
                print(f"\nNo se encontraron habilidades en la rama '{rama}'.")

        elif opcion == "5":
            metricas = medir_recorridos(arbol)
            for nombre in ("preorden", "inorden", "posorden"):
                info = metricas[nombre]
                print(f"\n--- RECORRIDO {nombre.upper()} ---")
                print(f"Tiempo: {info['tiempo_seg']:.6f} s | Memoria pico: {info['memoria_kb']:.2f} KB")
                for h in info["datos"]:
                    print(f"  [{h['codigo_habilidad']}] {h['clase']} -> {h['rama']} -> {h['tecnica']}")

        elif opcion == "6":
            return
        else:
            print("\nOpcion no valida. Intente de nuevo.")
