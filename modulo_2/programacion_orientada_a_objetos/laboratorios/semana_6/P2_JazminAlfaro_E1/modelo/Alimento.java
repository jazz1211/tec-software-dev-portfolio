package modelo;

public abstract class Alimento {
    private String codigo;
    private String nombre;
    private String familia;
    private String porcion;
    private double kcal;
    private String nivelGlicemico;
    private boolean gluten;
    private boolean fibra;
    private boolean sodio;
    private boolean antioxidantes;

    public Alimento(String codigo, String nombre, String familia,
            String porcion, double kcal, String nivelGlicemico,
            boolean gluten, boolean fibra, boolean sodio,
            boolean antioxidantes) {
        setCodigo(codigo);
        setNombre(nombre);
        this.familia = familia;
        this.porcion = porcion;
        setKcal(kcal);
        this.nivelGlicemico = nivelGlicemico;
        this.gluten = gluten;
        this.fibra = fibra;
        this.sodio = sodio;
        this.antioxidantes = antioxidantes;
    }

    // El resultado incluye "kcal" y los grupos con aporte positivo.
    public abstract Aporte calcularAporte(double cantidad);
    protected double calcularKcal(double cantidad) {
        if (!Double.isFinite(cantidad) || cantidad <= 0) {
            throw new IllegalArgumentException(
                    "La cantidad de porciones debe ser positiva y válida.");
        }

        double resultado = kcal * cantidad;
        if (!Double.isFinite(resultado)) {
            throw new IllegalArgumentException("El resultado de kcal es demasiado grande.");
        }
        return resultado;
    }

    public String getCodigo() {
        return codigo;
    }

    public void setCodigo(String codigo) {
        if (codigo == null || codigo.trim().isEmpty()) {
            throw new IllegalArgumentException("El código no puede estar vacío.");
        }
        this.codigo = codigo;
    }

    public String getNombre() {
        return nombre;
    }

    public void setNombre(String nombre) {
        if (nombre == null || nombre.trim().isEmpty()) {
            throw new IllegalArgumentException("El nombre no puede estar vacío.");
        }
        this.nombre = nombre;
    }

    public String getFamilia() {
        return familia;
    }

    public void setFamilia(String familia) {
        this.familia = familia;
    }

    public String getPorcion() {
        return porcion;
    }

    public void setPorcion(String porcion) {
        this.porcion = porcion;
    }

    public double getKcal() {
        return kcal;
    }

    public void setKcal(double kcal) {
        if (!Double.isFinite(kcal) || kcal < 0) {
            throw new IllegalArgumentException(
                    "Las kcal deben ser válidas y no negativas.");
        }
        this.kcal = kcal;
    }

    public String getNivelGlicemico() {
        return nivelGlicemico;
    }

    public void setNivelGlicemico(String nivelGlicemico) {
        this.nivelGlicemico = nivelGlicemico;
    }

    public boolean isGluten() {
        return gluten;
    }

    public void setGluten(boolean gluten) {
        this.gluten = gluten;
    }

    public boolean isFibra() {
        return fibra;
    }

    public void setFibra(boolean fibra) {
        this.fibra = fibra;
    }

    public boolean isSodio() {
        return sodio;
    }

    public void setSodio(boolean sodio) {
        this.sodio = sodio;
    }

    public boolean isAntioxidantes() {
        return antioxidantes;
    }

    public void setAntioxidantes(boolean antioxidantes) {
        this.antioxidantes = antioxidantes;
    }

    @Override
    public String toString() {
        return codigo + " - " + nombre
                + " (" + kcal + " kcal por " + porcion + ")";
    }
}