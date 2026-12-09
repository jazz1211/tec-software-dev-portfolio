"""
Módulo 2: historial de partidas y búsquedas.

Compara búsquedas lineales y binarias por ID, nickname parcial,
rango de fechas y dificultad. Los índices se construyen al entrar
al módulo y su costo se mide por separado.

El tiempo de búsqueda es la mediana de tres ejecuciones. La memoria
se mide en una ejecución separada; mostrar y verificar resultados
queda fuera de las mediciones.

Si los datos cambian, es necesario reconstruir los índices.
"""

from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime

from mediciones import (
    medir_memoria_pico,
    medir_tiempo_repetido,
    mostrar_metricas,
)
from utilidades.colores import AZUL, ROJO, AMARILLO, VERDE, titulo


LIMITE_RESULTADOS = 20

COLORES_BUSQUEDA = {
    "1": AZUL,
    "2": ROJO,
    "3": AMARILLO,
    "4": VERDE,
}


def _indexar(partidas, campo):
    """Devuelve las partidas ordenadas por "campo" y la lista de claves."""
    ordenadas = sorted(partidas, key=lambda p: p[campo])
    return ordenadas, [p[campo] for p in ordenadas]


def construir_indices(jugadores, partidas):
    """Construye los índices que reutilizarán las búsquedas binarias.

    Args:
        jugadores: Lista de jugadores.
        partidas: Lista de partidas.

    Returns:
        Diccionario con las partidas ordenadas por ID de jugador, fecha y
        dificultad (con sus listas de claves), los jugadores agrupados por
        nickname y un índice de sufijos para buscar texto parcial.
    """
    partidas_por_id, claves_id = _indexar(partidas, "id_jugador")
    partidas_por_fecha, claves_fecha = _indexar(partidas, "fecha")
    partidas_por_dificultad, claves_dificultad = _indexar(
        partidas, "dificultad"
    )

    jugadores_por_nombre = {}
    for jugador in jugadores:
        nombre = jugador["nickname"].casefold()
        jugadores_por_nombre.setdefault(nombre, []).append(jugador)

    # Los sufijos permiten buscar texto en cualquier posición del nombre.
    sufijos = sorted(
        (nombre[posicion:], nombre)
        for nombre in jugadores_por_nombre
        for posicion in range(len(nombre))
    )

    return {
        "partidas_por_id": partidas_por_id,
        "claves_id": claves_id,
        "partidas_por_fecha": partidas_por_fecha,
        "claves_fecha": claves_fecha,
        "partidas_por_dificultad": partidas_por_dificultad,
        "claves_dificultad": claves_dificultad,
        "jugadores_por_nombre": jugadores_por_nombre,
        "sufijos": sufijos,
        "claves_sufijos": [sufijo for sufijo, _ in sufijos],
    }


def _buscar_rango_binario(registros, claves, minimo, maximo):
    """Devuelve los registros cuyas claves están en el rango inclusivo."""
    inicio = bisect_left(claves, minimo)
    fin = bisect_right(claves, maximo)
    return registros[inicio:fin]


def _normalizar_texto(texto):
    """Valida que el texto no esté vacío y lo prepara para comparar."""
    if not texto:
        raise ValueError("El texto de búsqueda no puede estar vacío.")
    return texto.casefold()


def buscar_id_lineal(partidas, id_jugador):
    """Devuelve las partidas del jugador con el ID indicado."""
    return [p for p in partidas if p["id_jugador"] == id_jugador]


def buscar_id_binaria(indices, id_jugador):
    """Busca las partidas en el índice ordenado por ID."""
    return _buscar_rango_binario(
        indices["partidas_por_id"],
        indices["claves_id"],
        id_jugador,
        id_jugador,
    )


def buscar_nickname_lineal(jugadores, texto):
    """Busca texto no vacío en cualquier posición del nickname."""
    objetivo = _normalizar_texto(texto)
    return [
        jugador
        for jugador in jugadores
        if objetivo in jugador["nickname"].casefold()
    ]


def buscar_nickname_binaria(indices, texto):
    """Busca texto no vacío mediante el índice de sufijos.

    Los sufijos que comienzan con el texto forman un bloque contiguo en el
    índice ordenado; se localiza su inicio y se recorre hasta que termina.
    Los resultados salen agrupados por nickname, no en el orden original.
    """
    objetivo = _normalizar_texto(texto)
    sufijos = indices["sufijos"]
    posicion = bisect_left(indices["claves_sufijos"], objetivo)
    nombres_encontrados = set()

    while posicion < len(sufijos):
        sufijo, nombre = sufijos[posicion]
        if not sufijo.startswith(objetivo):
            break

        nombres_encontrados.add(nombre)
        posicion += 1

    resultados = []
    for nombre in sorted(nombres_encontrados):
        resultados.extend(indices["jugadores_por_nombre"][nombre])

    return resultados


def buscar_fechas_lineal(partidas, fecha_inicio, fecha_fin):
    """Devuelve las partidas dentro del intervalo, inclusive."""
    return [
        p for p in partidas
        if fecha_inicio <= p["fecha"] <= fecha_fin
    ]


def buscar_fechas_binaria(indices, fecha_inicio, fecha_fin):
    """Busca el intervalo inclusivo en el índice ordenado por fecha."""
    return _buscar_rango_binario(
        indices["partidas_por_fecha"],
        indices["claves_fecha"],
        fecha_inicio,
        fecha_fin,
    )


def buscar_dificultad_lineal(partidas, dificultad):
    """Devuelve las partidas con la dificultad indicada."""
    return [p for p in partidas if p["dificultad"] == dificultad]


def buscar_dificultad_binaria(indices, dificultad):
    """Busca la dificultad indicada en el índice ordenado."""
    return _buscar_rango_binario(
        indices["partidas_por_dificultad"],
        indices["claves_dificultad"],
        dificultad,
        dificultad,
    )


def _comparar(
    funcion_lineal,
    args_lineal,
    funcion_binaria,
    args_binaria,
    campo_id,
    color="",
):
    """Mide ambas búsquedas y compara sus IDs fuera de las mediciones.

    Args:
        funcion_lineal: Búsqueda lineal.
        args_lineal: Argumentos de la búsqueda lineal.
        funcion_binaria: Búsqueda binaria.
        args_binaria: Argumentos de la búsqueda binaria.
        campo_id: Campo de los registros usado para comparar resultados.
        color: Color de los títulos impresos.

    Returns:
        Los registros encontrados por la búsqueda lineal.
    """
    resultados = {}

    for nombre, funcion, args in (
        ("lineal", funcion_lineal, args_lineal),
        ("binaria", funcion_binaria, args_binaria),
    ):
        encontrados, tiempo = medir_tiempo_repetido(
            funcion, *args, repeticiones=3
        )
        memoria = medir_memoria_pico(funcion, *args)
        resultados[nombre] = (encontrados, tiempo, memoria)

    for nombre, (encontrados, tiempo, memoria) in resultados.items():
        print(titulo(f"\n--- Búsqueda {nombre} ---", color))
        mostrar_metricas(tiempo, memoria)
        print(f"Resultados: {len(encontrados)}")

    lineal = resultados["lineal"][0]
    binaria = resultados["binaria"][0]

    if (Counter(r[campo_id] for r in lineal)
            == Counter(r[campo_id] for r in binaria)):
        print(
            titulo("\nVerificación: ", color)
            + "ambas búsquedas devolvieron los mismos IDs."
        )
    else:
        print(
            titulo("\nADVERTENCIA: ", color)
            + "las búsquedas devolvieron IDs diferentes."
        )

    return lineal


def _formatear_campos(campos, color):
    """Une pares (etiqueta, valor) con la etiqueta resaltada en color."""
    return "\n" + "\n".join(
        titulo(f"{etiqueta}: ", color) + valor for etiqueta, valor in campos
    )


def _mostrar_resultados(
    resultados, jugadores_por_id, habilidades_por_codigo, color=""
):
    """Muestra hasta LIMITE_RESULTADOS registros de forma legible.

    Distingue partidas (tienen "id_partida") de jugadores.
    """
    if not resultados:
        print("\nNo se encontraron resultados.")
        return

    cantidad = min(len(resultados), LIMITE_RESULTADOS)
    print(
        titulo("\nResultados: ", color)
        + f"mostrando {cantidad} de {len(resultados)}."
    )

    for registro in resultados[:LIMITE_RESULTADOS]:
        if "id_partida" in registro:
            jugador = jugadores_por_id.get(registro["id_jugador"], {})
            habilidad = habilidades_por_codigo.get(
                registro["codigo_habilidad"], {}
            )
            campos = (
                ("Partida", registro["id_partida"]),
                (
                    "Jugador",
                    f"{jugador.get('nickname', 'Desconocido')} "
                    f"({registro['id_jugador']})",
                ),
                ("Aldea", str(jugador.get("aldea", "Desconocida"))),
                ("Fecha", str(registro["fecha"])),
                ("Dificultad", str(registro["dificultad"])),
                (
                    "Técnica",
                    f"{habilidad.get('tecnica', 'Desconocida')} "
                    f"({registro['codigo_habilidad']})",
                ),
            )
        else:
            campos = (
                (
                    "Jugador",
                    f"{registro['nickname']} ({registro['id_jugador']})",
                ),
                ("Aldea", str(registro["aldea"])),
                ("Prioridad", str(registro["prioridad"])),
            )

        print(_formatear_campos(campos, color))

    restantes = len(resultados) - cantidad
    if restantes:
        print(f"\n... y {restantes} resultados adicionales.")


def _fecha_valida(texto):
    """Comprueba que la fecha sea válida y use AAAA-MM-DD."""
    try:
        fecha = datetime.strptime(texto, "%Y-%m-%d")
        return fecha.strftime("%Y-%m-%d") == texto
    except ValueError:
        return False


def _preparar_id(jugadores, partidas, indices):
    """Pide un ID y arma la comparación; None si la entrada es inválida."""
    id_jugador = input("ID del jugador: ").strip()

    if not id_jugador:
        print("Ingrese un ID.")
        return None

    return (
        buscar_id_lineal, (partidas, id_jugador),
        buscar_id_binaria, (indices, id_jugador),
        "id_partida",
    )


def _preparar_nickname(jugadores, partidas, indices):
    """Pide un nickname parcial y arma la comparación."""
    texto = input("Parte del nickname: ").strip()

    if not texto:
        print("Ingrese al menos un carácter.")
        return None

    return (
        buscar_nickname_lineal, (jugadores, texto),
        buscar_nickname_binaria, (indices, texto),
        "id_jugador",
    )


def _preparar_fechas(jugadores, partidas, indices):
    """Pide un rango de fechas y arma la comparación."""
    fecha_inicio = input("Fecha inicial (AAAA-MM-DD): ").strip()
    fecha_fin = input("Fecha final (AAAA-MM-DD): ").strip()

    if not _fecha_valida(fecha_inicio) or not _fecha_valida(fecha_fin):
        print("Ingrese fechas válidas con formato AAAA-MM-DD.")
        return None

    if fecha_inicio > fecha_fin:
        print("La fecha inicial no puede ser posterior a la final.")
        return None

    return (
        buscar_fechas_lineal, (partidas, fecha_inicio, fecha_fin),
        buscar_fechas_binaria, (indices, fecha_inicio, fecha_fin),
        "id_partida",
    )


def _preparar_dificultad(jugadores, partidas, indices):
    """Pide una dificultad (1, 2 o 3) y arma la comparación."""
    texto = input("Dificultad (1, 2 o 3): ").strip()

    if texto not in ("1", "2", "3"):
        print("La dificultad debe ser 1, 2 o 3.")
        return None

    dificultad = int(texto)
    return (
        buscar_dificultad_lineal, (partidas, dificultad),
        buscar_dificultad_binaria, (indices, dificultad),
        "id_partida",
    )


# código: (encabezado, descripción del menú, función que lee la consulta)
BUSQUEDAS = {
    "1": ("BÚSQUEDA POR ID", "Buscar partidas por ID de jugador",
          _preparar_id),
    "2": ("BÚSQUEDA POR NICKNAME", "Buscar jugadores por nickname parcial",
          _preparar_nickname),
    "3": ("BÚSQUEDA POR FECHAS", "Buscar partidas por rango de fechas",
          _preparar_fechas),
    "4": ("BÚSQUEDA POR DIFICULTAD", "Buscar partidas por dificultad",
          _preparar_dificultad),
}


def _preparar_historial(partidas, asignaciones):
    """Combina partidas y asignaciones sin modificar las listas de origen.

    Devuelve None y avisa si una asignación no tiene los campos y tipos
    necesarios o si el historial contiene IDs de partida duplicados.
    """
    campos_tipos = {
        "id_partida": str,
        "id_jugador": str,
        "fecha": str,
        "codigo_habilidad": str,
        "dificultad": int,
    }

    for numero, asignacion in enumerate(asignaciones, start=1):
        if not isinstance(asignacion, dict):
            print(
                "Integración cancelada: "
                f"la asignación {numero} no es un registro válido."
            )
            return None

        faltantes = [campo for campo in campos_tipos if campo not in asignacion]
        if faltantes:
            print(
                "Integración cancelada: "
                f"a la asignación {numero} le faltan campos requeridos: "
                f"{', '.join(faltantes)}. No se generaron valores."
            )
            return None

        invalidos = [
            campo for campo, tipo in campos_tipos.items()
            if type(asignacion[campo]) is not tipo
        ]
        if invalidos:
            print(
                "Integración cancelada: "
                f"la asignación {numero} tiene tipos inválidos en: "
                f"{', '.join(invalidos)}."
            )
            return None

        if not _fecha_valida(asignacion["fecha"]):
            print(
                "Integración cancelada: "
                f"la fecha de la asignación {numero} no usa AAAA-MM-DD."
            )
            return None

    historial = [*partidas, *asignaciones]
    ids_vistos = set()
    for partida in historial:
        id_partida = partida["id_partida"]
        if id_partida in ids_vistos:
            print(
                "Integración cancelada: "
                f"el ID de partida '{id_partida}' está duplicado. "
                "No se descartó ni modificó ningún registro."
            )
            return None
        ids_vistos.add(id_partida)

    return historial


def menu_modulo2(jugadores, partidas, habilidades, asignaciones=None):
    """Permite comparar búsquedas y mostrar sus resultados.

    Construye los índices al entrar (midiendo su costo) y los reutiliza en
    todas las búsquedas binarias de la sesión.

    Args:
        jugadores: Lista de jugadores.
        partidas: Lista de partidas.
        habilidades: Lista de habilidades, usada para mostrar la técnica.
        asignaciones: Registros opcionales del módulo 1, solo para esta sesión.
    """
    partidas_historial = partidas
    if asignaciones:
        partidas_historial = _preparar_historial(partidas, asignaciones)
        if partidas_historial is None:
            return

    print("\nConstruyendo índices de búsqueda...")

    # La memoria se mide en una construcción aparte, que se libera antes de
    # construir el índice definitivo cuyo tiempo se mide.
    memoria = medir_memoria_pico(
        construir_indices, jugadores, partidas_historial
    )
    indices, tiempo = medir_tiempo_repetido(
        construir_indices, jugadores, partidas_historial, repeticiones=1
    )

    print("\nConstrucción de índices:")
    mostrar_metricas(tiempo, memoria)

    jugadores_por_id = {j["id_jugador"]: j for j in jugadores}
    habilidades_por_codigo = {
        h["codigo_habilidad"]: h for h in habilidades
    }

    while True:
        print(titulo("\n=== MÓDULO 2: HISTORIAL Y BÚSQUEDAS ===", AZUL))
        for codigo, (_, descripcion, _) in BUSQUEDAS.items():
            etiqueta = titulo(f"{codigo}.", VERDE)
            print(f"{etiqueta} {descripcion}")
        print(f"{titulo('5.', VERDE)} Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "5":
            return
        if opcion not in BUSQUEDAS:
            print("Opción no válida.")
            continue

        encabezado, _, preparar = BUSQUEDAS[opcion]
        color = COLORES_BUSQUEDA[opcion]
        print(titulo(f"\n=== {encabezado} ===", AZUL))

        consulta = preparar(jugadores, partidas_historial, indices)
        if consulta is None:
            continue

        resultados = _comparar(*consulta, color)
        _mostrar_resultados(
            resultados, jugadores_por_id, habilidades_por_codigo, color
        )
