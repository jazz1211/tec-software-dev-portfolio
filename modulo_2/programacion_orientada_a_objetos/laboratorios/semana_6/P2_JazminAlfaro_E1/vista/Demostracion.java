package vista;

import java.util.EnumMap;
import java.util.Map;
import modelo.*;

public class Demostracion {
    public static void main(String[] args) {
        Map<GrupoSimple, Double> equivalenciasCompuesto = new EnumMap<>(GrupoSimple.class);
        equivalenciasCompuesto.put(GrupoSimple.HARINAS, 1.0);
        equivalenciasCompuesto.put(GrupoSimple.PROTEINA, 1.0);

        Map<GrupoSimple, Double> equivalenciasBebida = new EnumMap<>(GrupoSimple.class);
        equivalenciasBebida.put(GrupoSimple.FRUTAS, 1.5);
        equivalenciasBebida.put(GrupoSimple.GRASAS, 1.0);

        Alimento[] alimentos = {
                new Harinas("HAR08", "Tortilla de maíz", "Harinas",
                        "1 unidad", 60, "No especificado",
                        false, false, false, false),

                new Compuesto("COM21", "Prensadita de pollo", "Compuesto",
                        "1 unidad", 220, "No especificado",
                        false, false, false, false, equivalenciasCompuesto),

                new BebidaOSuplemento("BEB01", "Aloe Beta", "Bebida",
                        "1 medida", 150, "No especificado",
                        false, false, false, false, equivalenciasBebida),

                new Libre("LIB01", "Agua natural", "Libre",
                        "1 vaso", 0, "No especificado",
                        false, false, false, false),

                new Lacteos("LAC01", "Ejemplo lácteo", "Lácteos",
                        "1 porción", 100, "No especificado",
                        false, false, false, false),

                new Vegetales("VEG01", "Ejemplo vegetal", "Vegetales",
                        "1 porción", 25, "No especificado",
                        false, false, false, false),

                new Frutas("FRU01", "Ejemplo fruta", "Frutas",
                        "1 porción", 60, "No especificado",
                        false, false, false, false),

                new Grasas("GRA01", "Ejemplo grasa", "Grasas",
                        "1 porción", 45, "No especificado",
                        false, false, false, false),

                new Proteinas("PRO01", "Ejemplo proteína", "Proteína",
                        "1 porción", 100, "No especificado",
                        false, false, false, false)
        };

        double[] cantidades = { 2, 1, 2, 1, 1, 1, 1, 1, 1 };
        System.out.println(
                "\n=================================================="
                        + "\n             MODELO DE ALIMENTOS"
                        + "\n           Demostración de aportes"
                        + "\n==================================================");

        for (int i = 0; i < alimentos.length; i++) {
            Alimento alimento = alimentos[i];
            Aporte aporte = alimento.calcularAporte(cantidades[i]);

            System.out.println(
                    "\n[" + alimento.getCodigo() + "] " + alimento.getNombre()
                            + "\n--------------------------------------------------"
                            + "\n  Porción de referencia : " + alimento.getPorcion()
                            + "\n  Cantidad seleccionada : " + cantidades[i]
                            + "\n  Energía total         : " + aporte.getKcal() + " kcal"
                            + "\n  Aportes por grupo:");

            if (aporte.getAportesPorGrupo().isEmpty()) {
                System.out.println("    Sin aportes a grupos simples.");
            } else {
                for (Map.Entry<GrupoSimple, Double> entrada : aporte.getAportesPorGrupo().entrySet()) {
                    System.out.println(
                            "    " + entrada.getKey() + ": "
                                    + entrada.getValue() + " porciones");
                }
            }
        }

        System.out.println("\n=================================================="
                + "\n              PRUEBA DE VALIDACIÓN"
                + "\n=================================================="
                + "\n  Intento: seleccionar cero porciones.");

        try {
            alimentos[0].calcularAporte(0);
            System.out.println("  ERROR: se aceptó una cantidad inválida.");
        } catch (IllegalArgumentException error) {
            System.out.println(
                    "  CORRECTO: dato inválido rechazado."
                            + "\n  Motivo: " + error.getMessage());
        }
        System.out.println("==================================================");
    }
}
