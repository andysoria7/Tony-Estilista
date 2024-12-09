document.getElementById('buscar-peluqueros').addEventListener('click', function() {
    const fechaTurno = document.getElementById('id_fecha_turno').value;
    const horaTurno = document.getElementById('id_hora_turno').value;
    
    console.log(`Fecha del turno: ${fechaTurno}, Hora del turno: ${horaTurno}`);  // Verifica los valores
    
    // Validación 1: Asegúrate de que se seleccionaron fecha y hora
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

    // Guardamos el peluquero actual seleccionado
    const peluqueroSelect = document.getElementById('id_peluquero');
    const peluqueroSeleccionado = peluqueroSelect.value;

    // Realizar la solicitud AJAX para obtener los peluqueros disponibles
    fetch(`/turnos/filtrar-peluqueros/?fecha_turno=${fechaTurno}&hora_turno=${horaTurno}`)
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    if (data.error) {
                        alert(data.error);  // Muestra el mensaje de error si no hay peluqueros disponibles
                        return;  // Detiene la ejecución si ya no hay peluqueros disponibles
                    }
                });
            }
            return response.json();  // Convertir la respuesta en JSON
        })
        .then(data => {
            console.log('Peluqueros disponibles:', data);  // Verifica la respuesta

            // Limpiar el select de peluqueros solo si no hay error y hay peluqueros disponibles
            if (data.peluqueros.length > 0) {
                peluqueroSelect.innerHTML = ''; // Modifique esta linea.
            }

            // Validación 2: Si todos los peluqueros están ocupados, no mostrar ninguno
            if (data.turnosExistentes.length > 0 && data.peluqueros.length === 0) {
                Swal.fire({
                    title: '¡Todos los peluqueros están ocupados en esta fecha y hora!',
                    text: 'No hay disponibilidad en esta fecha y hora.',
                    icon: 'error',  // Tipo de alerta
                    confirmButtonText: 'Aceptar',
                    confirmButtonColor: '#d33'  // Color del botón
                });
                return;  // Detiene la ejecución si todos los peluqueros están ocupados
            }

            // Validación 3: Filtrar solo los peluqueros con fecha_disponible distinta a la fecha seleccionada
            const peluquerosDisponibles = data.peluqueros.filter(peluquero => {
                return !peluquero.fecha_disponible || peluquero.fecha_disponible !== fechaTurno;
            });

            // Si no hay peluqueros disponibles
            if (peluquerosDisponibles.length === 0) {
                Swal.fire({
                    title: '¡No hay peluqueros disponibles!',
                    text: 'No hay peluqueros disponibles en esta fecha',
                    icon: 'error',  // Tipo de alerta
                    confirmButtonText: 'Aceptar',
                    confirmButtonColor: '#d33'  // Color del botón
                });
                return;  // Detiene la ejecución si no hay peluqueros disponibles
            }

            // Agregar opciones de peluqueros al select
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

            // Restaurar el peluquero seleccionado previamente si sigue siendo válido
            if (peluqueroSeleccionado) {
                const optionSeleccionada = peluqueroSelect.querySelector(`option[value="${peluqueroSeleccionado}"]`);
                if (optionSeleccionada) {
                    optionSeleccionada.selected = true;
                }
            }

        })
        .catch(error => {
            console.error('Error al obtener los peluqueros:', error);
        });
});