package modelo;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;

public class Compuesto extends Alimento {
    private Map<GrupoSimple, Double> equivalencias;

    public Compuesto(String codigo, String nombre, String familia,
                     String porcion, double kcal, String nivelGlicemico,
                     boolean gluten, boolean fibra, boolean sodio,
                     boolean antioxidantes,
                     Map<GrupoSimple, Double> equivalencias) {

        super(codigo, nombre, familia, porcion, kcal, nivelGlicemico,
              gluten, fibra, sodio, antioxidantes);
        setEquivalencias(equivalencias);
    }

    public Map<GrupoSimple, Double> getEquivalencias() {
        return Collections.unmodifiableMap(equivalencias);
    }

    public void setEquivalencias(Map<GrupoSimple, Double> equivalencias) {
        if (equivalencias == null || equivalencias.isEmpty()) {
            throw new IllegalArgumentException(
                "Un compuesto debe tener al menos una equivalencia."
            );
        }

        Map<GrupoSimple, Double> copia = new EnumMap<>(GrupoSimple.class);

        for (Map.Entry<GrupoSimple, Double> entrada : equivalencias.entrySet()) {
            Double valor = entrada.getValue();

            if (entrada.getKey() == null || valor == null
                    || !Double.isFinite(valor) || valor <= 0) {
                throw new IllegalArgumentException(
                    "Cada equivalencia debe tener un grupo y una cantidad positiva."
                );
            }
            copia.put(entrada.getKey(), valor);
        }

        this.equivalencias = copia;
    }

    @Override
    public Aporte calcularAporte(double cantidad) {
        double kcalCalculadas = calcularKcal(cantidad);
        Map<GrupoSimple, Double> aportes = new EnumMap<>(GrupoSimple.class);

        for (Map.Entry<GrupoSimple, Double> entrada : equivalencias.entrySet()) {
            aportes.put(entrada.getKey(), entrada.getValue() * cantidad);
        }

        return new Aporte(kcalCalculadas, aportes);
    }
}
