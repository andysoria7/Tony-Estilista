document.addEventListener('DOMContentLoaded', function() {
    flatpickr("#id_fecha_turno", {
        dateFormat: "Y-m-d",  // Formato para enviar al servidor
        altInput: true,       // Activar el input alternativo
        altFormat: "d-m-Y",   // Formato visible en el input (día-mes-año)
        minDate: "today",     // La fecha mínima será hoy
        maxDate: new Date().fp_incr(365), // Máximo un año adelante
        locale: "es",         // Configuración en español
        defaultDate: "today"  // Seleccionar la fecha de hoy por defecto
    });
});