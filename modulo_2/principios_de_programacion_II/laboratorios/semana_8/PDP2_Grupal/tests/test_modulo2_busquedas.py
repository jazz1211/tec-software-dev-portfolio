"""Pruebas del historial y las búsquedas del módulo 2."""

import unittest
from collections import Counter
from unittest.mock import patch

from modulo2_busquedas import (
    _fecha_valida,
    _mostrar_resultados,
    buscar_dificultad_binaria,
    buscar_dificultad_lineal,
    buscar_fechas_binaria,
    buscar_fechas_lineal,
    buscar_id_binaria,
    buscar_id_lineal,
    buscar_nickname_binaria,
    buscar_nickname_lineal,
    construir_indices,
    menu_modulo2,
)


def crear_jugador(identificador, nickname, aldea, prioridad):
    """Crea un jugador de ejemplo."""
    return {
        "id_jugador": identificador,
        "nickname": nickname,
        "aldea": aldea,
        "prioridad": prioridad,
    }


def crear_partida(identificador, id_jugador, fecha, habilidad, dificultad):
    """Crea una partida de ejemplo."""
    return {
        "id_partida": identificador,
        "id_jugador": id_jugador,
        "fecha": fecha,
        "codigo_habilidad": habilidad,
        "dificultad": dificultad,
    }


def crear_asignacion(
    identificador="PAR-ASG-000001",
    id_jugador="J-1",
    fecha="2026-03-01",
    habilidad="H-1",
    dificultad=2,
):
    """Crea una asignación con el esquema producido por el módulo 1."""
    return {
        "id_partida": identificador,
        "id_jugador": id_jugador,
        "nickname": "Naruto",
        "prioridad": "premium",
        "aldea": "Hoja",
        "fecha": fecha,
        "codigo_habilidad": habilidad,
        "dificultad": dificultad,
    }


class PruebasBusquedasModulo2(unittest.TestCase):
    def setUp(self):
        self.jugadores = [
            crear_jugador("J-1", "Naruto", "Hoja", "premium"),
            crear_jugador("J-2", "Sasuke", "Hoja", "competitivo"),
            crear_jugador("J-3", "NARUTO", "Hoja", "estandar"),
            crear_jugador("J-4", "Banana", "Arena", "estandar"),
        ]
        # Las partidas están desordenadas a propósito.
        self.partidas = [
            crear_partida("P-3", "J-2", "2026-03-31", "H-2", 3),
            crear_partida("P-1", "J-1", "2026-03-01", "H-1", 1),
            crear_partida("P-4", "J-3", "2026-04-01", "H-1", 3),
            crear_partida("P-2", "J-1", "2026-03-15", "H-1", 2),
        ]
        self.indices = construir_indices(self.jugadores, self.partidas)

    def verificar_ids(self, lineal, binaria, campo, esperados):
        """Compara IDs sin depender del orden de los resultados."""
        self.assertEqual(Counter(r[campo] for r in lineal), Counter(esperados))
        self.assertEqual(Counter(r[campo] for r in binaria), Counter(esperados))

    @staticmethod
    def texto_impreso(salida):
        """Une todo lo que se imprimió durante la prueba."""
        return "\n".join(str(llamada) for llamada in salida.call_args_list)

    def test_id_exacto(self):
        for identificador, esperados in (
            ("J-1", ["P-1", "P-2"]),
            ("J-2", ["P-3"]),
            ("J-9", []),
            ("J", []),
        ):
            with self.subTest(id_jugador=identificador):
                self.verificar_ids(
                    buscar_id_lineal(self.partidas, identificador),
                    buscar_id_binaria(self.indices, identificador),
                    "id_partida",
                    esperados,
                )

    def test_nickname_parcial_y_mayusculas(self):
        for texto, esperados in (
            ("aru", ["J-1", "J-3"]),
            ("SAS", ["J-2"]),
            ("nana", ["J-4"]),
            ("xyz", []),
        ):
            with self.subTest(texto=texto):
                self.verificar_ids(
                    buscar_nickname_lineal(self.jugadores, texto),
                    buscar_nickname_binaria(self.indices, texto),
                    "id_jugador",
                    esperados,
                )

    def test_nickname_con_varias_coincidencias_no_duplica_jugador(self):
        self.verificar_ids(
            buscar_nickname_lineal(self.jugadores, "ana"),
            buscar_nickname_binaria(self.indices, "ana"),
            "id_jugador",
            ["J-4"],
        )

    def test_nickname_vacio_se_rechaza(self):
        with self.assertRaises(ValueError):
            buscar_nickname_lineal(self.jugadores, "")
        with self.assertRaises(ValueError):
            buscar_nickname_binaria(self.indices, "")

    def test_fechas_incluyen_ambos_extremos(self):
        self.verificar_ids(
            buscar_fechas_lineal(self.partidas, "2026-03-01", "2026-03-31"),
            buscar_fechas_binaria(self.indices, "2026-03-01", "2026-03-31"),
            "id_partida",
            ["P-1", "P-2", "P-3"],
        )

    def test_fecha_sin_resultados(self):
        self.verificar_ids(
            buscar_fechas_lineal(self.partidas, "2025-01-01", "2025-12-31"),
            buscar_fechas_binaria(self.indices, "2025-01-01", "2025-12-31"),
            "id_partida",
            [],
        )

    def test_dificultades(self):
        for dificultad, esperados in (
            (1, ["P-1"]),
            (2, ["P-2"]),
            (3, ["P-3", "P-4"]),
            (4, []),
        ):
            with self.subTest(dificultad=dificultad):
                self.verificar_ids(
                    buscar_dificultad_lineal(self.partidas, dificultad),
                    buscar_dificultad_binaria(self.indices, dificultad),
                    "id_partida",
                    esperados,
                )

    def test_listas_vacias(self):
        indices = construir_indices([], [])

        self.assertEqual(buscar_id_lineal([], "J-1"), [])
        self.assertEqual(buscar_id_binaria(indices, "J-1"), [])
        self.assertEqual(buscar_nickname_lineal([], "aru"), [])
        self.assertEqual(buscar_nickname_binaria(indices, "aru"), [])
        self.assertEqual(
            buscar_fechas_lineal([], "2026-01-01", "2026-12-31"), []
        )
        self.assertEqual(
            buscar_fechas_binaria(indices, "2026-01-01", "2026-12-31"), []
        )
        self.assertEqual(buscar_dificultad_lineal([], 1), [])
        self.assertEqual(buscar_dificultad_binaria(indices, 1), [])

    def test_validacion_de_fechas(self):
        for fecha in ("2026-03-01", "2024-02-29"):
            with self.subTest(fecha=fecha):
                self.assertTrue(_fecha_valida(fecha))

        for fecha in ("2026-02-29", "2026-3-1", "01-03-2026", ""):
            with self.subTest(fecha=fecha):
                self.assertFalse(_fecha_valida(fecha))

    @patch("builtins.print")
    def test_mostrar_partida_con_jugador_y_tecnica(self, salida):
        jugadores_por_id = {j["id_jugador"]: j for j in self.jugadores}
        habilidades = {"H-1": {"codigo_habilidad": "H-1", "tecnica": "Rasengan"}}

        _mostrar_resultados([self.partidas[1]], jugadores_por_id, habilidades)

        texto = self.texto_impreso(salida)
        self.assertIn("Naruto", texto)
        self.assertIn("Rasengan", texto)
        self.assertIn("P-1", texto)

    @patch("builtins.print")
    def test_mostrar_resultados_limita_la_salida(self, salida):
        jugadores = [
            crear_jugador(f"J-{i}", f"Ninja{i}", "Hoja", "estandar")
            for i in range(25)
        ]

        _mostrar_resultados(jugadores, {}, {})

        texto = self.texto_impreso(salida)
        self.assertIn("mostrando 20 de 25", texto)
        self.assertIn("5 resultados adicionales", texto)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["2", "aru", "5"])
    def test_menu_busca_nickname_y_regresa(self, _entrada, salida):
        menu_modulo2(self.jugadores, self.partidas, [])

        texto = self.texto_impreso(salida)
        self.assertIn("mismos IDs", texto)
        self.assertIn("Naruto", texto)
        self.assertIn("NARUTO", texto)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["1", "J-1", "5"])
    def test_menu_integra_asignacion_en_busqueda_de_historial(
        self, _entrada, salida
    ):
        asignaciones = [crear_asignacion()]
        partidas_originales = self.partidas.copy()
        asignaciones_originales = asignaciones.copy()

        menu_modulo2(
            self.jugadores, self.partidas, [], asignaciones=asignaciones
        )

        texto = self.texto_impreso(salida)
        self.assertIn("PAR-ASG-000001", texto)
        self.assertIn("mismos IDs", texto)
        self.assertEqual(self.partidas, partidas_originales)
        self.assertEqual(asignaciones, asignaciones_originales)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["3", "2026-03-01", "2026-03-01", "5"])
    def test_menu_incluye_asignacion_en_busqueda_por_fecha(
        self, _entrada, salida
    ):
        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[crear_asignacion()],
        )

        self.assertIn("PAR-ASG-000001", self.texto_impreso(salida))

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["4", "2", "5"])
    def test_menu_incluye_asignacion_en_busqueda_por_dificultad(
        self, _entrada, salida
    ):
        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[crear_asignacion()],
        )

        self.assertIn("PAR-ASG-000001", self.texto_impreso(salida))

    @patch("builtins.input")
    @patch("builtins.print")
    def test_id_duplicado_cancela_integracion_con_aviso(
        self, salida, entrada
    ):
        asignacion = crear_asignacion(identificador="P-1")

        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[asignacion],
        )

        texto = self.texto_impreso(salida)
        self.assertIn("Integración cancelada", texto)
        self.assertIn("P-1", texto)
        self.assertIn("No se descartó ni modificó", texto)
        entrada.assert_not_called()

    @patch("builtins.input")
    @patch("builtins.print")
    def test_asignacion_incompleta_cancela_sin_inventar_datos(
        self, salida, entrada
    ):
        asignacion = crear_asignacion()
        del asignacion["fecha"]

        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[asignacion],
        )

        texto = self.texto_impreso(salida)
        self.assertIn("le faltan campos requeridos: fecha", texto)
        self.assertIn("No se generaron valores", texto)
        entrada.assert_not_called()

    @patch("builtins.input")
    @patch("builtins.print")
    def test_tipo_incompatible_cancela_integracion(
        self, salida, entrada
    ):
        asignacion = crear_asignacion(dificultad="2")

        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[asignacion],
        )

        texto = self.texto_impreso(salida)
        self.assertIn("tiene tipos inválidos", texto)
        self.assertIn("dificultad", texto)
        entrada.assert_not_called()

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["2", "aru", "5"])
    def test_integrar_asignaciones_no_cambia_busqueda_por_nickname(
        self, _entrada, salida
    ):
        menu_modulo2(
            self.jugadores,
            self.partidas,
            [],
            asignaciones=[crear_asignacion()],
        )

        texto = self.texto_impreso(salida)
        self.assertIn("Naruto", texto)
        self.assertNotIn("PAR-ASG-000001", texto)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["3", "2026-03-31", "2026-03-01", "9", "5"])
    def test_menu_rechaza_rango_invertido_y_opcion_invalida(
        self, _entrada, salida
    ):
        menu_modulo2(self.jugadores, self.partidas, [])

        texto = self.texto_impreso(salida)
        self.assertIn("no puede ser posterior", texto)
        self.assertIn("Opción no válida", texto)
        self.assertNotIn("mismos IDs", texto)


if __name__ == "__main__":
    unittest.main()
