"""Pruebas de las herramientas de medición de tiempo y memoria."""

import tracemalloc
import unittest
from unittest.mock import patch

from mediciones import (
    medir_memoria,
    medir_memoria_pico,
    medir_tiempo,
    medir_tiempo_repetido,
    mostrar_metricas,
)


def crear_lista(cantidad):
    """Función de prueba que asigna una lista de "cantidad" elementos."""
    return list(range(cantidad))


class PruebasMediciones(unittest.TestCase):
    def test_medir_tiempo_devuelve_resultado_y_duracion(self):
        resultado, duracion = medir_tiempo(crear_lista, 5)

        self.assertEqual(resultado, [0, 1, 2, 3, 4])
        self.assertGreaterEqual(duracion, 0)

    def test_medir_tiempo_repetido_ejecuta_cada_repeticion(self):
        llamadas = []

        def registrar():
            llamadas.append(1)
            return len(llamadas)

        resultado, tiempo = medir_tiempo_repetido(registrar, repeticiones=3)

        self.assertEqual(len(llamadas), 3)
        self.assertEqual(resultado, 3)
        self.assertGreaterEqual(tiempo, 0)

    def test_repeticiones_invalidas(self):
        for repeticiones in (0, -2, 2.5, True):
            with self.subTest(repeticiones=repeticiones):
                with self.assertRaises(ValueError):
                    medir_tiempo_repetido(
                        crear_lista, 1, repeticiones=repeticiones
                    )

    def test_memoria_crece_con_lo_asignado(self):
        _, pequena = medir_memoria(crear_lista, 10)
        _, grande = medir_memoria(crear_lista, 100_000)

        self.assertGreater(grande, pequena)
        self.assertFalse(tracemalloc.is_tracing())

    def test_memoria_pico_devuelve_solo_el_numero(self):
        memoria = medir_memoria_pico(crear_lista, 1000)

        self.assertIsInstance(memoria, float)
        self.assertGreater(memoria, 0)

    def test_medicion_anidada_se_rechaza(self):
        def medir_dentro():
            return medir_memoria(crear_lista, 1)

        with self.assertRaises(RuntimeError):
            medir_memoria(medir_dentro)
        self.assertFalse(tracemalloc.is_tracing())

    @patch("builtins.print")
    def test_mostrar_metricas(self, salida):
        mostrar_metricas(0.5, 12.345)

        texto = "".join(str(llamada) for llamada in salida.call_args_list)
        self.assertIn("0.500000", texto)
        self.assertIn("12.35", texto)


if __name__ == "__main__":
    unittest.main()
