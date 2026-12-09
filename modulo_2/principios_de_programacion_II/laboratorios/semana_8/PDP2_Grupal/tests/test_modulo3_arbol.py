"""Pruebas automatizadas del árbol de habilidades."""

import unittest
from unittest.mock import patch

from modulo3_arbol import (
    ArbolHabilidades,
    construir_arbol_con_metricas,
    medir_recorridos,
    menu_modulo3,
)

def crear_habilidad(codigo, clase, rama, tecnica):
    """Crea una habilidad de ejemplo."""
    return {
        "codigo_habilidad": codigo,
        "clase": clase,
        "rama": rama,
        "tecnica": tecnica,
    }


class PruebasArbolHabilidades(unittest.TestCase):
    def setUp(self):
        self.habilidades = [
            crear_habilidad("H-2", "Ninjutsu", "Fuego", "Bola de fuego"),
            crear_habilidad("H-1", "Genjutsu", "Ocular", "Tsukuyomi"),
            crear_habilidad("H-3", "Ninjutsu", "Viento", "Rasengan"),
            crear_habilidad("H-4", "Ninjutsu", "Fuego", "Llamas"),
        ]
        self.arbol = ArbolHabilidades()

        for habilidad in self.habilidades:
            self.arbol.insertar(habilidad)

    def test_arbol_vacio(self):
        arbol = ArbolHabilidades()

        self.assertIsNone(arbol.raiz)
        self.assertEqual(arbol.total_nodos, 0)
        self.assertEqual(arbol.preorden(), [])
        self.assertEqual(arbol.inorden(), [])
        self.assertEqual(arbol.posorden(), [])
        self.assertIsNone(arbol.buscar_por_codigo("H-1"))
        self.assertEqual(arbol.buscar_por_nombre("Rasen"), [])
        self.assertEqual(arbol.habilidades_por_rama("Fuego"), [])

    def test_recorridos(self):
        self.assertEqual(self.arbol.total_nodos, 4)

        self.assertEqual(
            [h["codigo_habilidad"] for h in self.arbol.preorden()],
            ["H-2", "H-1", "H-3", "H-4"],
        )
        self.assertEqual(
            [h["codigo_habilidad"] for h in self.arbol.inorden()],
            ["H-1", "H-2", "H-4", "H-3"],
        )
        self.assertEqual(
            [h["codigo_habilidad"] for h in self.arbol.posorden()],
            ["H-1", "H-4", "H-3", "H-2"],
        )

    def test_clave_duplicada_actualiza_sin_agregar_nodo(self):
        actualizada = crear_habilidad(
            "H-2", "Ninjutsu", "Fuego", "Gran bola de fuego"
        )
        self.arbol.insertar(actualizada)

        self.assertEqual(self.arbol.total_nodos, 4)
        self.assertEqual(
            self.arbol.buscar_por_codigo("H-2")["tecnica"],
            "Gran bola de fuego",
        )

    def test_buscar_por_codigo(self):
        self.assertEqual(
            self.arbol.buscar_por_codigo(" h-1 ")["tecnica"],
            "Tsukuyomi",
        )
        self.assertIsNone(self.arbol.buscar_por_codigo("H-99"))

    def test_buscar_nombre_parcial(self):
        resultados = self.arbol.buscar_por_nombre(" RASEN ")

        self.assertEqual([h["codigo_habilidad"] for h in resultados], ["H-3"])
        self.assertEqual(self.arbol.buscar_por_nombre("inexistente"), [])

    def test_habilidades_por_rama(self):
        resultados = self.arbol.habilidades_por_rama(" fuego ")

        self.assertEqual(
            [h["codigo_habilidad"] for h in resultados],
            ["H-2", "H-4"],
        )
        self.assertEqual(self.arbol.habilidades_por_rama("Agua"), [])

    def test_jerarquia(self):
        jerarquia = self.arbol.obtener_jerarquia()

        self.assertEqual(
            [h["tecnica"] for h in jerarquia["Ninjutsu"]["Fuego"]],
            ["Bola de fuego", "Llamas"],
        )
        self.assertEqual(
            jerarquia["Genjutsu"]["Ocular"][0]["tecnica"],
            "Tsukuyomi",
        )

    def test_construccion_y_metricas(self):
        arbol, metricas = construir_arbol_con_metricas(self.habilidades)

        self.assertEqual(arbol.total_nodos, 4)
        self.assertEqual(metricas["nodos"], 4)
        self.assertGreaterEqual(metricas["tiempo_seg"], 0)
        self.assertGreaterEqual(metricas["memoria_kb"], 0)

    def test_metricas_de_recorridos(self):
        resultados = medir_recorridos(self.arbol)

        for nombre in ("preorden", "inorden", "posorden"):
            with self.subTest(recorrido=nombre):
                self.assertEqual(resultados[nombre]["cantidad"], 4)
                self.assertEqual(len(resultados[nombre]["datos"]), 4)
                self.assertGreaterEqual(resultados[nombre]["tiempo_seg"], 0)
                self.assertGreaterEqual(resultados[nombre]["memoria_kb"], 0)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["2", "H-3", "6"])
    def test_menu_busca_codigo_y_regresa(self, entrada, salida):
        menu_modulo3(self.habilidades)

        texto = "\n".join(str(llamada) for llamada in salida.call_args_list)
        self.assertIn("Rasengan", texto)
        self.assertIn("H-3", texto)


if __name__ == "__main__":
    unittest.main()
