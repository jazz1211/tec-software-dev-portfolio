# Modelo de alimentos: entregable 1

> **Nota Inicial:** Para visualizar este documento con su formato
> en VS Code, abra `README.md` y presione **Cmd + Shift + V** en Mac o
> **Ctrl + Shift + V** en Windows.

Proyecto en Java que representa alimentos y calcula sus kilocalorías y
aportes a seis grupos simples según la cantidad de porciones seleccionada.

## Tabla de contenido

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Diseño](#diseño)
4. [Rúbrica e implementación](#rúbrica-e-implementación)
5. [Resultados de la demostración](#resultados-de-la-demostración)
6. [Validaciones](#validaciones)

## Estructura

- `P2_JazminAlfaro_E1/modelo/`: clases de alimentos, grupos y resultados.
- `P2_JazminAlfaro_E1/vista/Demostracion.java`: demostración y prueba de validación.
- `P2_JazminAlfaro_E1/control/`: clase reservada para próximos entregables.
- `DiagramaUML/`: diagramas de clases en formato PDF y drawio.
- `README.md`: documentación e instrucciones de ejecución.

## Ejecución

**En VS Code:**

1. Abrir la carpeta `P2_JazminAlfaro_E1` como proyecto.
2. Abrir `vista/Demostracion.java`.
3. Pulsar **Run** sobre el método `main`.

## Diseño

`Alimento` y `AlimentoSimple` son clases abstractas. Las subclases usan
`extends` y llaman a sus superclases mediante `super(...)`. Los datos
comunes de `Alimento` son privados.

El método abstracto `calcularAporte(double cantidad)` recibe la cantidad
de porciones seleccionadas y devuelve un `Aporte` con las kcal y los
aportes por grupo. Es abstracto porque cada rama calcula los aportes a
grupos de manera distinta:

- **Alimento simple:** aporta la cantidad seleccionada a su propio grupo.
- **Compuesto:** multiplica sus equivalencias obligatorias por la cantidad.
- **Bebida o suplemento:** multiplica sus equivalencias, si tiene.
- **Libre:** no aporta porciones a grupos simples.

Todas las ramas calculan las kcal según la cantidad seleccionada. El
auxiliar protegido `calcularKcal` reutiliza ese cálculo y valida la cantidad.

## Rúbrica e implementación

| Criterio | Puntos | Implementación en el proyecto |
|---|---:|---|
| Jerarquía y UML 2.5 coherentes | 25 | El PDF representa la jerarquía y las clases de apoyo; el código está en `modelo/`. |
| Herencia, abstracción, `protected` y `super` | 25 | `Alimento` y `AlimentoSimple` son abstractas. Las subclases usan `extends` y `super(...)`; `calcularKcal` es `protected`. |
| Cálculo polimórfico de aportes | 35 | `Demostracion.java` llama a `calcularAporte` mediante referencias de tipo `Alimento`. |
| Validaciones y evidencia | 15 | El modelo valida los datos y la demostración muestra el rechazo de cero porciones. |
| **Total** | **100** | La calificación final corresponde a la evaluación del curso. |

## Resultados de la demostración

La ejecución produjo los siguientes resultados:

| Caso | Cantidad | Resultado obtenido |
|---|---:|---|
| HAR08, tortilla de maíz | 2 | 120 kcal y 2 Harinas |
| COM21, prensadita de pollo | 1 | 220 kcal, 1 Harina y 1 Proteína |
| BEB01, Aloe Beta | 2 | 300 kcal, 3 Frutas y 2 Grasas |
| LIB01, agua natural | 1 | 0 kcal y ningún aporte a grupos |

La demostración también crea ejemplos de **Lácteos**, **Vegetales**, **Frutas**,
**Grasas** y **Proteínas**. Los alimentos adicionales y los indicadores utilizados
son datos de prueba.

## Validaciones

El modelo rechaza códigos o nombres vacíos, kcal negativas y cantidades
de porciones no positivas. Las equivalencias deben tener un grupo simple
válido y una cantidad positiva. Un compuesto debe tener al menos una
equivalencia; una bebida puede tener un mapa vacío.

La demostración intenta seleccionar cero porciones y muestra:

```text
Intento: seleccionar cero porciones.
CORRECTO: dato inválido rechazado.
Motivo: La cantidad de porciones debe ser positiva y válida.
```