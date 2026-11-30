package modelo;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;

public class Aporte {
    private final double kcal;
    private final Map<GrupoSimple, Double> aportesPorGrupo;

    public Aporte(double kcal, Map<GrupoSimple, Double> aportesPorGrupo) {
        if (!Double.isFinite(kcal) || kcal < 0) {
            throw new IllegalArgumentException(
                "Las kcal deben ser válidas y no negativas."
            );
        }
        if (aportesPorGrupo == null) {
            throw new IllegalArgumentException(
                "El mapa de aportes no puede ser nulo."
            );
        }

        EnumMap<GrupoSimple, Double> copia = new EnumMap<>(GrupoSimple.class);

        for (Map.Entry<GrupoSimple, Double> entrada : aportesPorGrupo.entrySet()) {
            Double cantidad = entrada.getValue();

            if (entrada.getKey() == null || cantidad == null
                    || !Double.isFinite(cantidad) || cantidad <= 0) {
                throw new IllegalArgumentException(
                    "Cada aporte debe tener un grupo y una cantidad positiva."
                );
            }
            copia.put(entrada.getKey(), cantidad);
        }

        this.kcal = kcal;
        this.aportesPorGrupo = Collections.unmodifiableMap(copia);
    }

    public double getKcal() {
        return kcal;
    }

    public Map<GrupoSimple, Double> getAportesPorGrupo() {
        return aportesPorGrupo;
    }

    @Override
    public String toString() {
        return "Kcal: " + kcal + ", aportes: " + aportesPorGrupo;
    }
}