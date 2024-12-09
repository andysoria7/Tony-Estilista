const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
const deleteButton = document.getElementById('deleteBtn');
const cancelarTurnosUrl = deleteButton.getAttribute('data-url');  // Cambia la URL a 'cancelar-turnos-masivos/' si lo has cambiado

// Función para cancelar turnos seleccionados
function cancelarSelectedTurns() {
    const selectedCheckboxes = document.querySelectorAll('.turno-checkbox:checked');
    const ids = Array.from(selectedCheckboxes).map(checkbox => checkbox.value);
    
    if (ids.length === 0) {
        Swal.fire({
            icon: 'warning',
            title: 'No se han seleccionado turnos',
            text: 'Seleccione al menos un turno para cancelar.',
            confirmButtonText: 'Aceptar'
        });
        return;
    }

    // SweetAlert para confirmar la cancelación
    Swal.fire({
        title: '¿Estás seguro que quieres cancelar estos turnos?',
        text: 'Esta acción no se puede deshacer.',
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#3085d6',
        cancelButtonColor: '#d33',
        cancelButtonText: 'Cancelar',
        confirmButtonText: 'Sí, cancelar!'
    }).then((result) => {
        if (result.isConfirmed) {
            // Crear un formulario para enviar los IDs al servidor
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = cancelarTurnosUrl; // Usar la URL para cancelar aquí
            form.innerHTML = `<input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">`; // Usar el token CSRF aquí

            ids.forEach(id => {
                const input = document.createElement('input');
                input.type = 'hidden';
                input.name = 'turno_ids';
                input.value = id;
                form.appendChild(input);
            });

            document.body.appendChild(form);
            form.submit();
        }
    });
}

// Función para seleccionar/deseleccionar todos los checkboxes
function toggleCheckboxes(masterCheckbox) {
    const checkboxes = document.querySelectorAll('.turno-checkbox');
    checkboxes.forEach(checkbox => {
        checkbox.checked = masterCheckbox.checked;
    });
}

// Verifica si hay un parámetro de éxito en la URL
const urlParams = new URLSearchParams(window.location.search);
if (urlParams.has('successCancelTurns')) {
    // Muestra el SweetAlert de éxito
    Swal.fire({
        icon: 'success',
        title: '¡Cancelado!',
        text: 'Los turnos han sido cancelados exitosamente.',
        confirmButtonText: 'Aceptar'
    });
}