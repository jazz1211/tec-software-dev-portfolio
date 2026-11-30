package modelo;

import java.util.Collections;

public class Libre extends Alimento {

    public Libre(String codigo, String nombre, String familia,
                 String porcion, double kcal, String nivelGlicemico,
                 boolean gluten, boolean fibra, boolean sodio,
                 boolean antioxidantes) {

        super(codigo, nombre, familia, porcion, kcal, nivelGlicemico,
              gluten, fibra, sodio, antioxidantes);
    }

    @Override
    public Aporte calcularAporte(double cantidad) {
        return new Aporte(calcularKcal(cantidad), Collections.emptyMap());
    }
}
