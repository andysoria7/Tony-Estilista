// Función que evita la tecla espacio
function evitarEspacio(event) {
    if (event.key === " " || event.keyCode === 32) {
        event.preventDefault(); // Evita que se use la barra espaciadora
    }
}

// Función que aplica la restricción a los campos
function aplicarRestriccionEspacio() {
    // Selecciona todos los campos donde se desea evitar espacios
    var campos = [
        document.getElementById("id_nombre"),
        document.getElementById("id_apellido"),
        document.getElementById("id_dni"),
        document.getElementById("id_nombre_usuario"),
        document.getElementById("id_email"),
        document.getElementById("id_telefono"),
        document.getElementById("id_contrasenia"),
        document.getElementById("id_confirmar_contrasenia"),
        document.getElementById("id_contrasenia_actual"),
        document.getElementById("id_nueva_contrasenia"),
        document.getElementById("id_confirmar_nueva_contrasenia"),
        document.getElementById("id_nueva_contrasena"),
        document.getElementById("id_confirmar_contrasena")
    ];

    // Aplica el eventListener a cada campo
    campos.forEach(function(campo) {
        if (campo) {
            campo.addEventListener("keydown", evitarEspacio);
        }
    });
}

// Espera a que el DOM esté completamente cargado antes de aplicar las restricciones
document.addEventListener("DOMContentLoaded", aplicarRestriccionEspacio);