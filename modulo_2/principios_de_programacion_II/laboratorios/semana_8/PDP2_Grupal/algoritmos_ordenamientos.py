"""Algoritmos de ordenamiento para el laboratorio de rendimiento.

Todas las funciones reciben "(datos, clave)", ordenan la lista en el lugar
de forma ascendente según "clave" y devuelven la misma lista.
"""

def bubble_sort(datos, clave):
    """Ordenamiento burbuja con salida anticipada. O(n²), estable."""
    for i in range(len(datos) - 1):
        hubo_cambio = False

        for j in range(len(datos) - 1 - i):
            if clave(datos[j]) > clave(datos[j + 1]):
                datos[j], datos[j + 1] = datos[j + 1], datos[j]
                hubo_cambio = True

        if not hubo_cambio:
            break
    return datos

def selection_sort(datos, clave):
    """Ordenamiento por selección. O(n²), no estable."""
    for i in range(len(datos) - 1):
        minimo = i

        for j in range(i + 1, len(datos)):
            if clave(datos[j]) < clave(datos[minimo]):
                minimo = j

        if minimo != i:
            datos[i], datos[minimo] = datos[minimo], datos[i]

    return datos

def insertion_sort(datos, clave):
    """Ordenamiento por inserción. O(n²) en el peor caso, estable."""
    for i in range(1, len(datos)):
        actual = datos[i]
        valor_actual = clave(actual)
        j = i - 1

        while j >= 0 and clave(datos[j]) > valor_actual:
            datos[j + 1] = datos[j]
            j -= 1

        datos[j + 1] = actual

    return datos

def quick_sort(datos, clave):
    """Quick Sort iterativo con partición de tres vías. No estable.

    Usa el elemento central como pivote y una pila explícita en lugar de
    recursión.
    """
    if len(datos) < 2:
        return datos

    pendientes = [(0, len(datos) - 1)]

    while pendientes:
        inicio, fin = pendientes.pop()
        if inicio >= fin:
            continue

        pivote = clave(datos[(inicio + fin) // 2])
        menor = inicio
        actual = inicio
        mayor = fin

        while actual <= mayor:
            valor = clave(datos[actual])

            if valor < pivote:
                datos[menor], datos[actual] = datos[actual], datos[menor]
                menor += 1
                actual += 1
            elif valor > pivote:
                datos[actual], datos[mayor] = datos[mayor], datos[actual]
                mayor -= 1
            else:
                actual += 1

        if inicio < menor - 1:
            pendientes.append((inicio, menor - 1))
        if mayor + 1 < fin:
            pendientes.append((mayor + 1, fin))

    return datos

def merge_sort(datos, clave):
    """Merge Sort iterativo (de abajo hacia arriba) con lista auxiliar.

    O(n log n), estable, con O(n) de memoria adicional.
    """
    n = len(datos)
    auxiliar = [None] * n
    ancho = 1

    while ancho < n:
        for inicio in range(0, n, 2 * ancho):
            medio = min(inicio + ancho, n)
            fin = min(inicio + 2 * ancho, n)
            izquierda = inicio
            derecha = medio

            for destino in range(inicio, fin):
                if izquierda < medio and (
                    derecha >= fin
                    or clave(datos[izquierda]) <= clave(datos[derecha])
                ):
                    auxiliar[destino] = datos[izquierda]
                    izquierda += 1
                else:
                    auxiliar[destino] = datos[derecha]
                    derecha += 1

            datos[inicio:fin] = auxiliar[inicio:fin]

        ancho *= 2

    return datos

ALGORITMOS = {
    "burbuja": bubble_sort,
    "seleccion": selection_sort,
    "insercion": insertion_sort,
    "quick": quick_sort,
    "merge": merge_sort,
}
