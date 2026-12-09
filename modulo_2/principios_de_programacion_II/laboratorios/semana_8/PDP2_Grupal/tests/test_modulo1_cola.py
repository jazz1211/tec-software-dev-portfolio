"""Pruebas automatizadas de la cola de prioridad y las asignaciones."""

import unittest
from unittest.mock import patch

from modulo1_cola import (
    ColaPrioridad,
    asignar_siguiente_jugador,
    comparar_ordenados_vs_desordenados,
    menu_modulo1,
)

def crear_jugador(identificador, prioridad):
    """Crea un jugador de ejemplo para las pruebas."""
    return {
        "id_jugador": identificador,
        "nickname": f"Ninja-{identificador}",
        "prioridad": prioridad,
        "aldea": "Hoja",
        "fecha_registro": "2026-01-15",
    }

class PruebasCola(unittest.TestCase):
    def test_cola_vacia(self):
        cola = ColaPrioridad()

        self.assertTrue(cola.esta_vacia())
        self.assertEqual(cola.tamano(), 0)
        self.assertIsNone(cola.desencolar())
        self.assertEqual(cola.ver_proximos(), [])

    def test_prioridad_y_orden_fifo(self):
        jugadores = [
            crear_jugador("J-1", "estandar"),
            crear_jugador("J-2", "premium"),
            crear_jugador("J-3", "competitivo"),
            crear_jugador("J-4", "premium"),
        ]
        cola = ColaPrioridad()
        cola.cargar_desde_lista(jugadores)

        orden = [cola.desencolar()["id_jugador"] for _ in jugadores]

        self.assertEqual(orden, ["J-2", "J-4", "J-3", "J-1"])
        self.assertTrue(cola.esta_vacia())

    def test_resumen_y_proximos(self):
        cola = ColaPrioridad()
        cola.cargar_desde_lista([
            crear_jugador("J-1", "estandar"),
            crear_jugador("J-2", "premium"),
            crear_jugador("J-3", "competitivo"),
        ])

        self.assertEqual(
            cola.resumen_espera(),
            {"premium": 1, "competitivo": 1, "estandar": 1, "total": 3},
        )
        self.assertEqual(
            [j["id_jugador"] for j in cola.ver_proximos(2)],
            ["J-2", "J-3"],
        )
        self.assertEqual(cola.tamano(), 3)

    def test_prioridad_desconocida_se_encola_como_estandar(self):
        cola = ColaPrioridad()
        cola.encolar(crear_jugador("J-1", "desconocida"))

        self.assertEqual(cola.resumen_espera()["estandar"], 1)
        self.assertEqual(cola.desencolar()["id_jugador"], "J-1")


class PruebasAsignaciones(unittest.TestCase):
    def test_asignacion_registra_jugador_y_no_modifica_partidas(self):
        cola = ColaPrioridad()
        cola.encolar(crear_jugador("J-1", "premium"))

        partidas = [{"id_partida": "PAR-001"}]
        habilidades = [{"codigo_habilidad": "HAB-001"}]
        asignaciones = []

        resultado = asignar_siguiente_jugador(
            cola, partidas, habilidades, asignaciones, dificultad=2
        )

        self.assertEqual(resultado["id_jugador"], "J-1")
        self.assertEqual(resultado["codigo_habilidad"], "HAB-001")
        self.assertEqual(resultado["dificultad"], 2)
        self.assertEqual(resultado["id_partida"], "PAR-ASG-000002")
        self.assertEqual(asignaciones, [resultado])
        self.assertEqual(partidas, [{"id_partida": "PAR-001"}])
        self.assertTrue(cola.esta_vacia())

    def test_asignar_con_cola_vacia(self):
        asignaciones = []

        resultado = asignar_siguiente_jugador(
            ColaPrioridad(), [], [], asignaciones
        )

        self.assertIsNone(resultado)
        self.assertEqual(asignaciones, [])

    def test_varias_asignaciones_tienen_ids_distintos(self):
        cola = ColaPrioridad()
        cola.cargar_desde_lista([
            crear_jugador("J-1", "premium"),
            crear_jugador("J-2", "estandar"),
        ])
        asignaciones = []
        habilidades = [{"codigo_habilidad": "HAB-001"}]

        primera = asignar_siguiente_jugador(
            cola, [], habilidades, asignaciones, dificultad=1
        )
        segunda = asignar_siguiente_jugador(
            cola, [], habilidades, asignaciones, dificultad=3
        )

        self.assertNotEqual(primera["id_partida"], segunda["id_partida"])
        self.assertEqual(len(asignaciones), 2)

    def test_sin_habilidades_usa_codigo_por_defecto(self):
        cola = ColaPrioridad()
        cola.encolar(crear_jugador("J-1", "premium"))

        resultado = asignar_siguiente_jugador(
            cola, [], [], [], dificultad=1
        )

        self.assertEqual(resultado["codigo_habilidad"], "HAB-001")


class PruebasComparacion(unittest.TestCase):
    def test_comparacion_atiende_todos_los_jugadores(self):
        jugadores = [
            crear_jugador("J-1", "estandar"),
            crear_jugador("J-2", "premium"),
            crear_jugador("J-3", "competitivo"),
        ]
        resultado = comparar_ordenados_vs_desordenados(jugadores)

        self.assertEqual(resultado["cantidad"], 3)

        for escenario in ("ordenados", "desordenados"):
            with self.subTest(escenario=escenario):
                self.assertEqual(resultado[escenario]["atendidos"], 3)
                self.assertGreaterEqual(resultado[escenario]["tiempo_seg"], 0)
                self.assertGreaterEqual(resultado[escenario]["memoria_kb"], 0)

    def test_comparacion_sin_jugadores(self):
        resultado = comparar_ordenados_vs_desordenados([])

        self.assertEqual(resultado["cantidad"], 0)
        self.assertEqual(resultado["ordenados"]["atendidos"], 0)
        self.assertEqual(resultado["desordenados"]["atendidos"], 0)


class PruebasMenu(unittest.TestCase):
    @patch("builtins.print")
    @patch("builtins.input", side_effect=["2", "6"])
    def test_asignar_y_volver(self, entrada, salida):
        jugadores = [crear_jugador("J-1", "premium")]
        habilidades = [{"codigo_habilidad": "HAB-001"}]
        asignaciones = []

        resultado = menu_modulo1(jugadores, [], habilidades, asignaciones)

        self.assertIs(resultado, asignaciones)
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["id_jugador"], "J-1")

if __name__ == "__main__":
    unittest.main()
