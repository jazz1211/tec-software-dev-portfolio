package modelo;

public class Frutas extends AlimentoSimple {

    public Frutas(String codigo, String nombre, String familia,
                  String porcion, double kcal, String nivelGlicemico,
                  boolean gluten, boolean fibra, boolean sodio,
                  boolean antioxidantes) {

        super(codigo, nombre, familia, porcion, kcal, nivelGlicemico,
              gluten, fibra, sodio, antioxidantes, GrupoSimple.FRUTAS);
    }
}
