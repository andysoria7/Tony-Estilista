document.getElementById('buscar-peluqueros').addEventListener('click', function() {
    const fechaTurno = document.getElementById('id_fecha_turno').value;
    const horaTurno = document.getElementById('id_hora_turno').value;

    if (!fechaTurno) {
        Swal.fire({
            title: '¡Debes seleccionar una fecha!',
            text: 'Debes seleccionar al menos una fecha.',
            icon: 'warning',
            confirmButtonText: 'Aceptar',
            confirmButtonColor: '#d33'
        });
        return;
    }

    const peluqueroSelect = document.getElementById('id_peluquero');
    const crearTurnoContainer = document.getElementById('crear-turno-container');
    const peluqueroContainer = document.getElementById('peluquero-container'); // Contenedor del combo de peluqueros
    
    // Limpiar el contenido previo del select
    peluqueroSelect.innerHTML = '';

    crearTurnoContainer.style.display = 'none'; 
    peluqueroContainer.style.display = 'none'; // Ocultar el contenedor al comenzar la búsqueda

    fetch(`/turnos/filtrar-peluqueros/?fecha_turno=${fechaTurno}&hora_turno=${horaTurno}`)
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    if (data.error) {
                        alert(data.error);
                        crearTurnoContainer.style.display = 'none';
                        peluqueroContainer.style.display = 'none'; // Asegurarse de ocultarlo en caso de error
                        return;
                    }
                });
            }
            return response.json();
        })
        .then(data => {
            if (data.turnosExistentes.length > 0 && data.peluqueros.length === 0) {
                Swal.fire({
                    title: '¡Todos los peluqueros están ocupados en esta fecha y hora!',
                    text: 'No hay disponibilidad en esta fecha y hora.',
                    icon: 'error',
                    confirmButtonText: 'Aceptar',
                    confirmButtonColor: '#d33'
                });
                crearTurnoContainer.style.display = 'none';
                peluqueroContainer.style.display = 'none';
                return;
            }

            const peluquerosDisponibles = data.peluqueros.filter(peluquero => {
                return !peluquero.fecha_disponible || peluquero.fecha_disponible !== fechaTurno;
            });

            if (peluquerosDisponibles.length === 0) {
                Swal.fire({
                    title: '¡No hay peluqueros disponibles!',
                    text: 'No hay peluqueros disponibles en esta fecha',
                    icon: 'error',
                    confirmButtonText: 'Aceptar',
                    confirmButtonColor: '#d33'
                });
                crearTurnoContainer.style.display = 'none';
                peluqueroContainer.style.display = 'none';
                return;
            }

            peluquerosDisponibles.forEach(peluquero => {
                const option = document.createElement('option');
                option.value = peluquero.id;
                option.textContent = peluquero.nombre;
                peluqueroSelect.appendChild(option);
            });

            // Mensaje de éxito al encontrar peluqueros
            Swal.fire({
                title: '¡Peluqueros encontrados!',
                text: 'Selecciona uno para continuar.',
                icon: 'success',
                confirmButtonText: 'Aceptar',
                confirmButtonColor: '#28a745' // Color verde
            });

            peluqueroContainer.style.display = 'block'; // Mostrar el combo de peluqueros si hay disponibles
            crearTurnoContainer.style.display = 'block'; // Mostrar el botón "Crear Mi Turno"
        })
        .catch(error => {
            console.error('Error al obtener los peluqueros:', error);
            crearTurnoContainer.style.display = 'none';
            peluqueroContainer.style.display = 'none'; // Asegurarse de ocultarlo en caso de error
        });
});