"""Colores y estilos compartidos para la consola."""

from colorama import Fore, Style, just_fix_windows_console

just_fix_windows_console()

AZUL = Fore.BLUE
ROJO = Fore.RED
AMARILLO = Fore.YELLOW
VERDE = Fore.GREEN

def titulo(texto, color):
    """Colorea un título y restablece el estilo de la terminal."""
    return f"{color}{texto}{Style.RESET_ALL}"