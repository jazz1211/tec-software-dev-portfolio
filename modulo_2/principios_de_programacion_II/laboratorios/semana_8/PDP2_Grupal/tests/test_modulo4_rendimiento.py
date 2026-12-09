"""Pruebas automatizadas del laboratorio de rendimiento."""

import random
import unittest
from collections import Counter
from operator import itemgetter
from unittest.mock import patch

from algoritmos_ordenamientos import ALGORITMOS
from modulo4_rendimiento import (
    _leer_valor,
    busqueda_binaria,
    busqueda_lineal,
    comparar_busquedas,
    comparar_ordenamiento,
    menu_modulo4,
    verificar_ordenamiento,
)


def identidad(valor):
    """Clave que devuelve el propio valor."""
    return valor


class GraficasSimuladas:
    """Sustituto de GraficasRendimiento que no abre ventanas."""

    figura = None

    def actualizar(self, resultados):
        """No hace nada."""

    def cerrar(self):
        """No hace nada."""


class PruebasOrdenamientos(unittest.TestCase):
    def test_casos_basicos(self):
        casos = (
            [],
            [7],
            [1, 2, 3, 4],
            [4, 3, 2, 1],
            [3, 1, 3, 2, 1],
            [-5, 0, -1, 8],
        )

        for nombre, algoritmo in ALGORITMOS.items():
            for datos in casos:
                with self.subTest(algoritmo=nombre, datos=datos):
                    copia = datos.copy()
                    resultado = algoritmo(copia, identidad)

                    self.assertIs(resultado, copia)
                    self.assertEqual(resultado, sorted(datos))

    def test_datos_aleatorios_reproducibles(self):
        generador = random.Random(42)
        datos = [generador.randint(-50, 50) for _ in range(100)]

        for nombre, algoritmo in ALGORITMOS.items():
            with self.subTest(algoritmo=nombre):
                self.assertEqual(
                    algoritmo(datos.copy(), identidad), sorted(datos)
                )

    def test_registros_con_claves_repetidas(self):
        datos = [
            {"id": "J-1", "edad": 20},
            {"id": "J-2", "edad": 15},
            {"id": "J-3", "edad": 20},
        ]

        for nombre, algoritmo in ALGORITMOS.items():
            with self.subTest(algoritmo=nombre):
                ordenados = algoritmo(datos.copy(), itemgetter("edad"))

                self.assertEqual([r["edad"] for r in ordenados], [15, 20, 20])
                self.assertEqual(
                    Counter(map(id, ordenados)), Counter(map(id, datos))
                )

    def test_comparacion_no_modifica_entrada(self):
        datos = [3, 1, 2, 1]

        for nombre, algoritmo in ALGORITMOS.items():
            with self.subTest(algoritmo=nombre):
                resultado = comparar_ordenamiento(
                    algoritmo, datos, identidad, repeticiones=1
                )

                self.assertEqual(datos, [3, 1, 2, 1])
                self.assertEqual(resultado["datos_ordenados"], [1, 1, 2, 3])
                self.assertGreaterEqual(resultado["tiempo_seg"], 0)
                self.assertGreaterEqual(resultado["memoria_kb"], 0)

    def test_repeticiones_invalidas(self):
        for repeticiones in (0, -1, 1.5, True):
            with self.subTest(repeticiones=repeticiones):
                with self.assertRaises(ValueError):
                    comparar_ordenamiento(
                        ALGORITMOS["merge"], [2, 1], identidad,
                        repeticiones=repeticiones,
                    )

    def test_algoritmo_incorrecto_se_detecta(self):
        def no_ordena(datos, clave):
            return datos

        with self.assertRaises(ValueError):
            comparar_ordenamiento(no_ordena, [2, 1], identidad, repeticiones=1)

    def test_verificacion_detecta_errores(self):
        datos = [{"valor": 1}, {"valor": 2}]
        clave = itemgetter("valor")

        self.assertTrue(verificar_ordenamiento(datos, datos.copy(), clave))
        self.assertFalse(verificar_ordenamiento(datos, datos[::-1], clave))
        self.assertFalse(verificar_ordenamiento(datos, [datos[0]], clave))


class PruebasBusquedas(unittest.TestCase):
    def test_limites_y_duplicados(self):
        datos = [1, 2, 2, 2, 4, 6]

        for valor, esperado in (
            (0, []),
            (1, [1]),
            (2, [2, 2, 2]),
            (3, []),
            (6, [6]),
            (7, []),
        ):
            with self.subTest(valor=valor):
                self.assertEqual(
                    busqueda_lineal(datos, identidad, valor), esperado
                )
                self.assertEqual(
                    busqueda_binaria(datos, identidad, valor), esperado
                )

    def test_lista_vacia(self):
        self.assertEqual(busqueda_lineal([], identidad, 1), [])
        self.assertEqual(busqueda_binaria([], identidad, 1), [])

    def test_registros_y_comparacion(self):
        datos = [
            {"id": "J-1", "edad": 15},
            {"id": "J-2", "edad": 20},
            {"id": "J-3", "edad": 20},
        ]
        resultado = comparar_busquedas(datos, itemgetter("edad"), 20)

        for metodo in ("lineal", "binaria"):
            with self.subTest(metodo=metodo):
                self.assertEqual(
                    [r["id"] for r in resultado[metodo]["coincidencias"]],
                    ["J-2", "J-3"],
                )
                self.assertGreaterEqual(resultado[metodo]["tiempo_seg"], 0)
                self.assertGreaterEqual(resultado[metodo]["memoria_kb"], 0)


class PruebasLecturaDeValor(unittest.TestCase):
    def test_valores_validos(self):
        for opcion, texto, esperado in (
            ("1", " NaRuto ", "naruto"),
            ("2", "25", 25),
            ("3", "2026-03-01", "2026-03-01"),
            ("4", "Premium", 1),
            ("5", "2024-02-29", "2024-02-29"),
            ("6", "3", 3),
        ):
            with self.subTest(opcion=opcion, texto=texto):
                with patch("builtins.input", return_value=texto):
                    self.assertEqual(_leer_valor(opcion), esperado)

    def test_valores_invalidos(self):
        for opcion, texto in (
            ("1", ""),
            ("2", "veinte"),
            ("3", "2026-3-1"),
            ("4", "legendario"),
            ("5", "2026-02-29"),
            ("6", "4"),
        ):
            with self.subTest(opcion=opcion, texto=texto):
                with patch("builtins.input", return_value=texto):
                    with self.assertRaises(ValueError):
                        _leer_valor(opcion)


@patch("builtins.print")
@patch("modulo4_rendimiento.GraficasRendimiento", GraficasSimuladas)
class PruebasMenu(unittest.TestCase):
    def setUp(self):
        self.jugadores = [
            {"nickname": "Naruto", "edad": 17},
            {"nickname": "NARUTO", "edad": 12},
            {"nickname": "Sasuke", "edad": 17},
        ]

    @staticmethod
    def texto_impreso(salida):
        return "\n".join(str(llamada) for llamada in salida.call_args_list)

    def test_ordena_y_busca_por_nickname(self, salida):
        entradas = ["1", "3", "quick,merge", "naruto", "0"]

        with patch("builtins.input", side_effect=entradas):
            menu_modulo4(self.jugadores, [])

        texto = self.texto_impreso(salida)
        self.assertIn("Ejecutando merge con 3 registros", texto)
        self.assertIn("Coincidencias: 2", texto)
        self.assertIn("mismos registros", texto)

    def test_valor_invalido_se_rechaza_antes_de_ordenar(self, salida):
        entradas = ["2", "3", "quick", "veinte", "0"]

        with patch("builtins.input", side_effect=entradas):
            menu_modulo4(self.jugadores, [])

        texto = self.texto_impreso(salida)
        self.assertIn("Valor no válido", texto)
        self.assertNotIn("Ejecutando", texto)

    def test_conjunto_sin_datos(self, salida):
        with patch("builtins.input", side_effect=["5", "0"]):
            menu_modulo4(self.jugadores, [])

        self.assertIn("No hay datos disponibles", self.texto_impreso(salida))


if __name__ == "__main__":
    unittest.main()
