package modelo;

import java.util.EnumMap;
import java.util.Map;

public abstract class AlimentoSimple extends Alimento {
    private GrupoSimple grupo;

    protected AlimentoSimple(
            String codigo, String nombre, String familia,
            String porcion, double kcal, String nivelGlicemico,
            boolean gluten, boolean fibra, boolean sodio,
            boolean antioxidantes, GrupoSimple grupo) {

        super(codigo, nombre, familia, porcion, kcal, nivelGlicemico,
              gluten, fibra, sodio, antioxidantes);

        if (grupo == null) {
            throw new IllegalArgumentException("El grupo no puede ser nulo.");
        }

        this.grupo = grupo;
    }

    public GrupoSimple getGrupo() {
        return grupo;
    }

    @Override
    public Aporte calcularAporte(double cantidad) {
        double kcalCalculadas = calcularKcal(cantidad);

        Map<GrupoSimple, Double> aportes = new EnumMap<>(GrupoSimple.class);
        aportes.put(grupo, cantidad);

        return new Aporte(kcalCalculadas, aportes);
    }
}
