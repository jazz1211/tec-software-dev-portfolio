"""
Módulo 4: laboratorio de rendimiento.

Compara ordenamientos y búsquedas sobre los datos cargados.

El tiempo es la mediana de tres ejecuciones. La memoria se mide en una
ejecución separada y representa el pico de asignaciones de Python durante
la operación. Las copias de entrada y las verificaciones no se incluyen.

Las gráficas se actualizan entre experimentos, no durante cada algoritmo.
"""

from collections import Counter
from datetime import datetime
from statistics import median

from algoritmos_ordenamientos import ALGORITMOS
from mediciones import (
    medir_memoria_pico,
    medir_tiempo,
    medir_tiempo_repetido,
    mostrar_metricas,
)
from utilidades.colores import AZUL, VERDE, titulo

PRIORIDADES = {"premium": 1, "competitivo": 2, "estandar": 3}
ALGORITMOS_LENTOS = {"burbuja", "seleccion", "insercion"}
LIMITE_RESULTADOS = 20
LIMITE_SIN_CONFIRMAR = 5000


def verificar_ordenamiento(original, ordenados, clave):
    """Comprueba que el resultado esté ordenado y conserve los mismos objetos.

    Args:
        original: Lista antes de ordenar.
        ordenados: Lista devuelta por el algoritmo.
        clave: Función que extrae el valor de comparación de un registro.

    Returns:
        True si el orden es no decreciente y no se perdieron ni duplicaron
        registros (se comparan por identidad de objeto).
    """
    en_orden = all(
        clave(anterior) <= clave(actual)
        for anterior, actual in zip(ordenados, ordenados[1:])
    )
    mismos_registros = Counter(map(id, original)) == Counter(map(id, ordenados))
    return en_orden and mismos_registros


def comparar_ordenamiento(algoritmo, datos, clave, repeticiones=3):
    """Mide tiempo y memoria de un algoritmo sobre copias de los datos.

    La memoria se mide en una ejecución aparte para que el seguimiento de
    asignaciones no distorsione los tiempos.

    Args:
        algoritmo: Función con firma "algoritmo(datos, clave)".
        datos: Lista de registros; no se modifica.
        clave: Función que extrae el valor de comparación de un registro.
        repeticiones: Número de ejecuciones cuya mediana es el tiempo.

    Returns:
        Diccionario con "datos_ordenados", "tiempo_seg" (mediana) y
        "memoria_kb".

    Raises:
        ValueError: Si "repeticiones" no es un entero positivo o si el
            algoritmo devuelve un resultado incorrecto.
    """
    if type(repeticiones) is not int or repeticiones < 1:
        raise ValueError("Las repeticiones deben ser un entero positivo.")

    memoria = medir_memoria_pico(algoritmo, datos.copy(), clave)

    tiempos = []
    ordenados = None
    for _ in range(repeticiones):
        ordenados = None  # libera la corrida anterior antes de la siguiente
        ordenados, tiempo = medir_tiempo(algoritmo, datos.copy(), clave)
        tiempos.append(tiempo)

    if not verificar_ordenamiento(datos, ordenados, clave):
        raise ValueError("El algoritmo perdió registros o quedó incorrecto.")

    return {
        "datos_ordenados": ordenados,
        "tiempo_seg": median(tiempos),
        "memoria_kb": memoria,
    }


def busqueda_lineal(datos, clave, valor):
    """Devuelve todos los registros cuya clave coincide con el valor."""
    return [registro for registro in datos if clave(registro) == valor]


def busqueda_binaria(datos, clave, valor):
    """Devuelve todos los registros cuya clave coincide con el valor.

    Requiere que "datos" esté ordenado por la misma "clave". Localiza los
    límites inferior y superior del rango de coincidencias, por lo que cuesta
    O(log n) comparaciones más la copia del rango encontrado.
    """
    izquierda, derecha = 0, len(datos)
    while izquierda < derecha:
        medio = (izquierda + derecha) // 2
        if clave(datos[medio]) < valor:
            izquierda = medio + 1
        else:
            derecha = medio

    inicio = izquierda
    derecha = len(datos)
    while izquierda < derecha:
        medio = (izquierda + derecha) // 2
        if clave(datos[medio]) <= valor:
            izquierda = medio + 1
        else:
            derecha = medio

    return datos[inicio:izquierda]


def comparar_busquedas(datos, clave, valor):
    """Mide ambas búsquedas y verifica que devuelvan los mismos registros.

    Args:
        datos: Lista ordenada por "clave".
        clave: Función que extrae el valor de comparación de un registro.
        valor: Valor exacto que se busca.

    Returns:
        Diccionario "{"lineal": ..., "binaria": ...}"; cada entrada tiene
        "coincidencias", "tiempo_seg" y "memoria_kb".

    Raises:
        ValueError: Si las búsquedas devuelven registros diferentes.
    """
    resultados = {}

    for nombre, funcion in (
        ("lineal", busqueda_lineal),
        ("binaria", busqueda_binaria),
    ):
        coincidencias, tiempo = medir_tiempo_repetido(
            funcion, datos, clave, valor, repeticiones=3
        )
        resultados[nombre] = {
            "coincidencias": coincidencias,
            "tiempo_seg": tiempo,
            "memoria_kb": medir_memoria_pico(funcion, datos, clave, valor),
        }

    lineal = resultados["lineal"]["coincidencias"]
    binaria = resultados["binaria"]["coincidencias"]
    if Counter(map(id, lineal)) != Counter(map(id, binaria)):
        raise ValueError("Las búsquedas devolvieron registros diferentes.")

    return resultados


class GraficasRendimiento:
    """Ventana de matplotlib con tiempo y memoria por experimento.

    Si matplotlib no está instalado, avisa una vez y los métodos no hacen
    nada. Se actualiza entre experimentos, fuera de las mediciones.
    """

    def __init__(self):
        self.plt = None
        self.figura = None
        self.ejes = None

        try:
            import matplotlib.pyplot as plt
        except ImportError:
            print(
                "Matplotlib no está instalado."
                "\nInstálalo con: python -m pip install matplotlib"
            )
            return

        self.plt = plt
        plt.ion()
        self.figura, self.ejes = plt.subplots(1, 2, figsize=(12, 5))
        plt.show(block=False)

    def actualizar(self, resultados):
        """Redibuja ambas gráficas con los experimentos acumulados.

        Args:
            resultados: Lista de diccionarios con "algoritmo", "tamano",
                "tiempo_seg" y "memoria_kb".
        """
        if self.figura is None or not resultados:
            return
        if not self.plt.fignum_exists(self.figura.number):
            return

        tiempo, memoria = self.ejes
        tiempo.clear()
        memoria.clear()

        etiquetas = [f"{r['algoritmo']}\n{r['tamano']}" for r in resultados]
        tiempo.bar(etiquetas, [r["tiempo_seg"] for r in resultados])
        tiempo.set_title("Tiempo de ordenamiento")
        tiempo.set_xlabel("Algoritmo y cantidad de registros")
        tiempo.set_ylabel("Mediana del tiempo (segundos)")
        tiempo.tick_params(axis="x", labelrotation=45)

        for algoritmo in dict.fromkeys(r["algoritmo"] for r in resultados):
            puntos = sorted(
                (r["tamano"], r["memoria_kb"])
                for r in resultados
                if r["algoritmo"] == algoritmo
            )
            memoria.plot(
                [x for x, _ in puntos],
                [y for _, y in puntos],
                marker="o",
                label=algoritmo,
            )

        memoria.set_title("Memoria pico por tamaño")
        memoria.set_xlabel("Cantidad de registros")
        memoria.set_ylabel("Pico de asignaciones de Python (KB)")
        memoria.set_xticks(sorted({r["tamano"] for r in resultados}))
        memoria.legend()
        memoria.grid(True, alpha=0.3)

        self.figura.tight_layout()
        self.figura.canvas.draw_idle()
        self.plt.pause(0.1)

    def cerrar(self):
        """Cierra la ventana y desactiva el modo interactivo."""
        if self.figura is not None:
            self.plt.close(self.figura)
            self.plt.ioff()


def _leer_tamanos(total):
    """Solicita los tamaños de muestra y los valida.

    Returns:
        Lista ordenada y sin repetidos, o None si la entrada no es válida.
    """
    texto = input(
        f"Registros disponibles: {total}"
        "\nTamaños separados por comas (ej. 500,5000): "
    )

    try:
        tamanos = sorted({int(t) for t in texto.split(",")})
    except ValueError:
        print("Ingrese números enteros separados por comas.")
        return None

    if any(t < 1 or t > total for t in tamanos):
        print("Los tamaños deben estar entre 1 y el total disponible.")
        return None

    if len(tamanos) < 2:
        print("Aviso: use varios tamaños para observar crecimiento.")

    return tamanos


def _leer_algoritmos():
    """Solicita uno o varios algoritmos de "ALGORITMOS".

    Returns:
        Lista de nombres sin repetidos, o None si la selección no es válida.
    """
    print(titulo("\nAlgoritmos disponibles:", AZUL))
    print(", ".join(titulo(nombre, VERDE) for nombre in ALGORITMOS))
    texto = input(
        "Escriba los nombres separados por comas, o 'todos': "
    ).strip().lower()

    if texto == "todos":
        return list(ALGORITMOS)

    nombres = list(dict.fromkeys(n.strip() for n in texto.split(",")))
    if any(nombre not in ALGORITMOS for nombre in nombres):
        print("Selección de algoritmos no válida.")
        return None

    return nombres


def _leer_valor(opcion):
    """Solicita el valor exacto de búsqueda según el conjunto elegido.

    Args:
        opcion: Código del menú ("1" nickname, "2" edad, "3" y "5" fechas,
            "4" prioridad, "6" dificultad).

    Returns:
        Valor ya convertido al mismo tipo que devuelve la clave de orden.

    Raises:
        ValueError: Si el texto está vacío o no es válido para el conjunto.
    """
    texto = input("Valor exacto a buscar: ").strip()
    if not texto:
        raise ValueError("El valor no puede estar vacío.")

    if opcion == "1":
        return texto.casefold()

    if opcion == "4":
        prioridad = texto.casefold()
        if prioridad not in PRIORIDADES:
            raise ValueError("Use premium, competitivo o estandar.")
        return PRIORIDADES[prioridad]

    if opcion in ("2", "6"):
        try:
            valor = int(texto)
        except ValueError:
            raise ValueError("Ingrese un número entero.") from None
        if opcion == "6" and valor not in (1, 2, 3):
            raise ValueError("La dificultad debe ser 1, 2 o 3.")
        return valor

    try:
        fecha = datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        fecha = None
    if fecha is None or fecha.strftime("%Y-%m-%d") != texto:
        raise ValueError("Use una fecha válida con formato AAAA-MM-DD.")

    return texto


def _mostrar_coincidencias(coincidencias):
    """Muestra hasta "LIMITE_RESULTADOS" registros encontrados."""
    total = len(coincidencias)
    print(f"\nMostrando {min(total, LIMITE_RESULTADOS)} de {total} coincidencias:")

    for registro in coincidencias[:LIMITE_RESULTADOS]:
        print(registro)

    if total > LIMITE_RESULTADOS:
        print(f"... y {total - LIMITE_RESULTADOS} más.")


def _mostrar_menu(criterios):
    """Imprime el menú: títulos y opciones con color, descripciones normales."""
    print(titulo("\n=== LABORATORIO DE RENDIMIENTO ===", AZUL))
    for codigo, (descripcion, _, _) in criterios.items():
        print(f"{titulo(codigo + '.', VERDE)} {descripcion}")
    print(f"{titulo('0.', VERDE)} Volver")


def _ejecutar_experimentos(datos, clave, tamanos, nombres, valor, descripcion):
    """Ordena las muestras, actualiza las gráficas y compara las búsquedas.

    La búsqueda se realiza sobre la muestra más grande, ordenada por el
    último algoritmo ejecutado.
    """
    resultados = []
    ordenados = None
    graficas = GraficasRendimiento()

    try:
        for tamano in tamanos:
            muestra = datos[:tamano]

            for nombre in nombres:
                ordenados = None
                print(f"\nEjecutando {nombre} con {tamano} registros...")

                resultado = comparar_ordenamiento(
                    ALGORITMOS[nombre], muestra, clave
                )
                ordenados = resultado.pop("datos_ordenados")
                resultados.append(
                    {"algoritmo": nombre, "tamano": tamano, **resultado}
                )

                mostrar_metricas(resultado["tiempo_seg"], resultado["memoria_kb"])
                print("Orden y registros verificados.")
                graficas.actualizar(resultados)

        print(titulo(f"\nBúsqueda exacta: {descripcion}", AZUL))
        print(f"Registros: {len(ordenados)} | Último algoritmo: {nombres[-1]}")
        comparacion = comparar_busquedas(ordenados, clave, valor)

        for nombre, resultado in comparacion.items():
            print(titulo(f"\nBúsqueda {nombre}:", AZUL))
            print(f"Coincidencias: {len(resultado['coincidencias'])}")
            mostrar_metricas(resultado["tiempo_seg"], resultado["memoria_kb"])

        print("\nVerificación: ambas búsquedas devolvieron los mismos registros.")
        _mostrar_coincidencias(comparacion["lineal"]["coincidencias"])

        if graficas.figura is not None:
            input("\nPresione Enter para cerrar las gráficas y continuar.")
    except ValueError as error:
        print(f"No se pudo completar el experimento: {error}")
    finally:
        graficas.cerrar()


def menu_modulo4(jugadores, partidas):
    """Menú del laboratorio de rendimiento.

    Args:
        jugadores: Lista de jugadores cargada por el menú principal.
        partidas: Lista de partidas cargada por el menú principal.
    """
    criterios = {
        "1": ("Jugadores por nickname", jugadores,
              lambda x: x["nickname"].casefold()),
        "2": ("Jugadores por edad", jugadores, lambda x: x["edad"]),
        "3": ("Jugadores por fecha de registro", jugadores,
              lambda x: x["fecha_registro"]),
        "4": ("Jugadores por prioridad", jugadores,
              lambda x: PRIORIDADES[x["prioridad"]]),
        "5": ("Partidas por fecha", partidas, lambda x: x["fecha"]),
        "6": ("Partidas por dificultad", partidas, lambda x: x["dificultad"]),
    }

    while True:
        _mostrar_menu(criterios)
        opcion = input("Seleccione un conjunto: ").strip()

        if opcion == "0":
            return
        if opcion not in criterios:
            print("Opción no válida.")
            continue

        descripcion, datos, clave = criterios[opcion]
        if not datos:
            print("No hay datos disponibles.")
            continue

        tamanos = _leer_tamanos(len(datos))
        if tamanos is None:
            continue

        nombres = _leer_algoritmos()
        if nombres is None:
            continue

        lentos = ALGORITMOS_LENTOS.intersection(nombres)
        if max(tamanos) > LIMITE_SIN_CONFIRMAR and lentos:
            confirmar = input(
                "Los algoritmos cuadráticos pueden tardar mucho. "
                "Cada prueba se ejecuta cuatro veces. ¿Continuar? (s/n): "
            ).strip().lower()
            if confirmar != "s":
                continue

        # Se valida antes de ordenar para no perder el experimento por un typo.
        try:
            valor = _leer_valor(opcion)
        except ValueError as error:
            print(f"Valor no válido: {error}")
            continue

        _ejecutar_experimentos(
            datos, clave, tamanos, nombres, valor, descripcion
        )
