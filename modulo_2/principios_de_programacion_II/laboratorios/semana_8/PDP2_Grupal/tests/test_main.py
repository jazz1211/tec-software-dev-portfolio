"""Pruebas de integración del menú principal."""

import unittest
from unittest.mock import patch

import main

class PruebasIntegracionMenuPrincipal(unittest.TestCase):
    @patch("builtins.print")
    @patch("builtins.input", side_effect=["1", "2", "1", "J-1", "5", "0"])
    def test_asignacion_del_modulo1_aparece_en_historial(
        self, _entrada, salida
    ):
        jugadores = [{
            "id_jugador": "J-1",
            "nickname": "Naruto",
            "prioridad": "premium",
            "aldea": "Hoja",
        }]
        partidas = []
        habilidades = []
        asignacion = {
            "id_partida": "PAR-ASG-000001",
            "id_jugador": "J-1",
            "nickname": "Naruto",
            "prioridad": "premium",
            "aldea": "Hoja",
            "fecha": "2026-03-01",
            "codigo_habilidad": "H-1",
            "dificultad": 2,
        }

        with (
            patch.object(
                main, "_cargar_y_validar",
                return_value=(jugadores, partidas, habilidades),
            ),
            patch.object(
                main, "menu_modulo1", return_value=[asignacion]
            ),
        ):
            main.main()

        texto = "\n".join(str(llamada) for llamada in salida.call_args_list)
        self.assertIn("PAR-ASG-000001", texto)
        self.assertIn("mismos IDs", texto)
        self.assertEqual(partidas, [])


if __name__ == "__main__":
    unittest.main()
