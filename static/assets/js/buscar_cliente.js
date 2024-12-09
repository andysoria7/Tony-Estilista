document.addEventListener('DOMContentLoaded', function() {
    $('#id_usuario').select2({
        placeholder: "Buscar cliente...",
        allowClear: true,
        width: '100%',
    }).addClass('form-control'); // Asegúrate de que se añada 'form-control'
    });