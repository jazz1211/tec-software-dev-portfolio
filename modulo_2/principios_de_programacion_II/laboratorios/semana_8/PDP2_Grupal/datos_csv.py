"""
Módulo de generación, carga y validación de archivos CSV.
Proyecto PDP2: Sistema de Emparejamiento (Naruto Shippuden).
Autor: Armando
"""

import csv
import os
import random
import time
import tracemalloc
from datetime import datetime, timedelta

# Carpeta base del proyecto (evita errores de ruta al ejecutar desde VS Code o IDLE)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARPETA_DATOS_DEFAULT = os.path.join(BASE_DIR, "datos")

# Catálogo real de técnicas de Naruto Shippuden: (codigo_habilidad, clase, rama, tecnica)
CATALOGO_HABILIDADES = [
    ("HAB-001", "Ninjutsu", "Viento", "Rasengan"),
    ("HAB-002", "Ninjutsu", "Viento", "Rasenshuriken"),
    ("HAB-003", "Ninjutsu", "Rayo", "Chidori"),
    ("HAB-004", "Ninjutsu", "Rayo", "Kirin"),
    ("HAB-005", "Ninjutsu", "Fuego", "Bola de Fuego"),
    ("HAB-006", "Ninjutsu", "Fuego", "Amaterasu"),
    ("HAB-007", "Ninjutsu", "Agua", "Dragon de Agua"),
    ("HAB-008", "Ninjutsu", "Agua", "Prision de Agua"),
    ("HAB-009", "Ninjutsu", "Tierra", "Muro de Tierra"),
    ("HAB-010", "Ninjutsu", "Tierra", "Pantano del Inframundo"),
    ("HAB-011", "Ninjutsu", "Clonacion", "Kage Bunshin no Jutsu"),
    ("HAB-012", "Ninjutsu", "Espacio-Tiempo", "Hiraishin no Jutsu"),
    ("HAB-013", "Taijutsu", "Puno Fuerte", "Loto Primario"),
    ("HAB-014", "Taijutsu", "Puno Fuerte", "Tigre Matutino"),
    ("HAB-015", "Taijutsu", "Puno Fuerte", "Polilla Nocturna"),
    ("HAB-016", "Taijutsu", "Puno Suave", "Ocho Trigramas 64 Palmas"),
    ("HAB-017", "Taijutsu", "Puno Suave", "Rotacion Celestial"),
    ("HAB-018", "Taijutsu", "Armas", "Danza de la Luna Creciente"),
    ("HAB-019", "Genjutsu", "Ocular", "Tsukuyomi"),
    ("HAB-020", "Genjutsu", "Ocular", "Kotoamatsukami"),
    ("HAB-021", "Genjutsu", "Ocular", "Izanagi"),
    ("HAB-022", "Genjutsu", "Sonido", "Canto de los Sapos"),
    ("HAB-023", "Senjutsu", "Modo Sabio", "Arte Sabio: Gran Bola Rasengan"),
    ("HAB-024", "Senjutsu", "Modo Sabio", "Arte Sabio: Tecnica Anfibia"),
]

# Personajes de Naruto Shippuden vinculados a su aldea canónica real: (nickname, aldea)
# El nickname es solo el primer nombre, tal como indica el enunciado.
PERSONAJES_NARUTO = [
    # Aldea Oculta de la Hoja (Konohagakure)
    ("Naruto", "Hoja"),
    ("Sasuke", "Hoja"),
    ("Sakura", "Hoja"),
    ("Kakashi", "Hoja"),
    ("Itachi", "Hoja"),
    ("Hinata", "Hoja"),
    ("Shikamaru", "Hoja"),
    ("Neji", "Hoja"),
    ("Rock", "Hoja"),
    ("Jiraiya", "Hoja"),
    ("Tsunade", "Hoja"),
    ("Orochimaru", "Hoja"),
    ("Minato", "Hoja"),
    ("Madara", "Hoja"),
    ("Obito", "Hoja"),
    ("Ino", "Hoja"),
    ("Choji", "Hoja"),
    ("Kiba", "Hoja"),
    ("Shino", "Hoja"),
    ("Tenten", "Hoja"),
    ("Sai", "Hoja"),
    ("Yamato", "Hoja"),
    ("Hashirama", "Hoja"),
    ("Tobirama", "Hoja"),
    ("Hiruzen", "Hoja"),
    # Aldea Oculta de la Arena (Sunagakure)
    ("Gaara", "Arena"),
    ("Temari", "Arena"),
    ("Kankuro", "Arena"),
    ("Sasori", "Arena"),
    ("Chiyo", "Arena"),
    ("Rasa", "Arena"),
    # Aldea Oculta de la Niebla (Kirigakure)
    ("Kisame", "Niebla"),
    ("Mei", "Niebla"),
    ("Yagura", "Niebla"),
    ("Chojuro", "Niebla"),
    ("Zabuza", "Niebla"),
    ("Haku", "Niebla"),
    ("Suigetsu", "Niebla"),
    # Aldea Oculta de la Nube (Kumogakure)
    ("Killer", "Nube"),
    ("Darui", "Nube"),
    ("Omoi", "Nube"),
    ("Karui", "Nube"),
    ("Samui", "Nube"),
    # Aldea Oculta de la Roca (Iwagakure)
    ("Deidara", "Roca"),
    ("Onoki", "Roca"),
    ("Kurotsuchi", "Roca"),
    ("Kitsuchi", "Roca"),
    ("Akatsuchi", "Roca"),
    # Aldea Oculta de la Lluvia (Amegakure)
    ("Nagato", "Lluvia"),
    ("Konan", "Lluvia"),
    ("Yahiko", "Lluvia"),
    ("Hanzo", "Lluvia"),
]

PRIORIDADES = ["premium", "competitivo", "estandar"]

def _resolver_carpeta(carpeta):
    """Convierte una ruta relativa en ruta absoluta respecto a este archivo."""
    if carpeta is None:
        return CARPETA_DATOS_DEFAULT
    if os.path.isabs(carpeta):
        return carpeta
    return os.path.join(BASE_DIR, carpeta)


def _fecha_aleatoria(inicio_anio=2022, fin_anio=2026):
    """Genera una fecha aleatoria en formato YYYY-MM-DD."""
    inicio = datetime(inicio_anio, 1, 1)
    fin = datetime(fin_anio, 11, 30)
    dias = (fin - inicio).days
    fecha = inicio + timedelta(days=random.randint(0, dias))
    return fecha.strftime("%Y-%m-%d")


def generar_csv(cantidad_jugadores=500, cantidad_partidas=500, carpeta="datos"):
    """
    Genera programáticamente y de forma desordenada los tres archivos CSV:
    habilidades.csv, jugadores.csv y partidas.csv.
    Cada jugador conserva su aldea canónica real de Naruto Shippuden.
    Garantiza que cada partida apunte a un jugador y una habilidad existentes.
    """
    ruta_carpeta = _resolver_carpeta(carpeta)
    os.makedirs(ruta_carpeta, exist_ok=True)
    tracemalloc.start()
    inicio = time.perf_counter()

    ruta_habilidades = os.path.join(ruta_carpeta, "habilidades.csv")
    ruta_jugadores = os.path.join(ruta_carpeta, "jugadores.csv")
    ruta_partidas = os.path.join(ruta_carpeta, "partidas.csv")

    # 1. Generar habilidades.csv (desordenadas)
    habilidades_lista = list(CATALOGO_HABILIDADES)
    random.shuffle(habilidades_lista)
    codigos_habilidades = [h[0] for h in habilidades_lista]

    with open(ruta_habilidades, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["codigo_habilidad", "clase", "rama", "tecnica"])
        for hab in habilidades_lista:
            escritor.writerow(hab)

    # 2. Generar jugadores.csv (IDs únicos, desordenados y con aldea canónica)
    ids_jugadores = [f"JUG-{i:06d}" for i in range(1, cantidad_jugadores + 1)]
    random.shuffle(ids_jugadores)

    with open(ruta_jugadores, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow([
            "id_jugador", "nickname", "edad",
            "fecha_registro", "prioridad", "aldea"
        ])
        for id_jug in ids_jugadores:
            nickname, aldea = random.choice(PERSONAJES_NARUTO)
            escritor.writerow([
                id_jug,
                nickname,
                random.randint(12, 45),
                _fecha_aleatoria(2021, 2025),
                random.choices(PRIORIDADES, weights=[20, 35, 45], k=1)[0],
                aldea
            ])

    # 3. Generar partidas.csv (apuntando a jugadores y habilidades existentes)
    ids_partidas = [f"PAR-{i:06d}" for i in range(1, cantidad_partidas + 1)]
    random.shuffle(ids_partidas)

    with open(ruta_partidas, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow([
            "id_partida", "id_jugador", "fecha",
            "codigo_habilidad", "dificultad"
        ])
        for id_par in ids_partidas:
            escritor.writerow([
                id_par,
                random.choice(ids_jugadores),
                _fecha_aleatoria(2023, 2026),
                random.choice(codigos_habilidades),
                random.randint(1, 3)
            ])

    tiempo_seg = time.perf_counter() - inicio
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "ruta_habilidades": ruta_habilidades,
        "ruta_jugadores": ruta_jugadores,
        "ruta_partidas": ruta_partidas,
        "tiempo_seg": tiempo_seg,
        "memoria_kb": pico_bytes / 1024
    }

def cargar_datos(carpeta="datos"):
    """
    Lee los tres archivos CSV y devuelve tres listas de diccionarios:
    (jugadores, partidas, habilidades).
    """
    ruta_carpeta = _resolver_carpeta(carpeta)
    ruta_jugadores = os.path.join(ruta_carpeta, "jugadores.csv")
    ruta_partidas = os.path.join(ruta_carpeta, "partidas.csv")
    ruta_habilidades = os.path.join(ruta_carpeta, "habilidades.csv")

    jugadores = []
    partidas = []
    habilidades = []

    with open(ruta_jugadores, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            fila["edad"] = int(fila["edad"])
            jugadores.append(fila)

    with open(ruta_partidas, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            fila["dificultad"] = int(fila["dificultad"])
            partidas.append(fila)

    with open(ruta_habilidades, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            habilidades.append(fila)

    return jugadores, partidas, habilidades


def validar_relaciones(jugadores, partidas, habilidades):
    """
    Verifica que cada partida tenga un id_jugador y un codigo_habilidad
    existentes en las listas cargadas.
    """
    ids_jugadores_validos = {j["id_jugador"] for j in jugadores}
    codigos_habilidades_validos = {h["codigo_habilidad"] for h in habilidades}

    errores_jugador = 0
    errores_habilidad = 0
    detalles = []

    for partida in partidas:
        id_par = partida["id_partida"]
        id_jug = partida["id_jugador"]
        cod_hab = partida["codigo_habilidad"]

        if id_jug not in ids_jugadores_validos:
            errores_jugador += 1
            if len(detalles) < 10:
                detalles.append(f"Partida {id_par}: id_jugador '{id_jug}' no existe.")

        if cod_hab not in codigos_habilidades_validos:
            errores_habilidad += 1
            if len(detalles) < 10:
                detalles.append(f"Partida {id_par}: codigo_habilidad '{cod_hab}' no existe.")

    return {
        "valido": (errores_jugador == 0 and errores_habilidad == 0),
        "total_jugadores": len(jugadores),
        "total_partidas": len(partidas),
        "total_habilidades": len(habilidades),
        "errores_jugador": errores_jugador,
        "errores_habilidad": errores_habilidad,
        "detalles": detalles
    }
