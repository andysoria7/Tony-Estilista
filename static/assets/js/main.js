// GRAFICO DE GANANCIAS TOTALES
document.addEventListener('DOMContentLoaded', function () {
    const canvasGanancias = document.getElementById('gananciasBarChart');
    if (canvasGanancias) { // Verifica que el canvas existe
        const ctxGanancias = canvasGanancias.getContext('2d');

        // Obtener las etiquetas y datos desde los atributos para ganancias
        const labelsGanancias = canvasGanancias.getAttribute('data-labels').split(',');
        const dataGanancias = canvasGanancias.getAttribute('data-data').split(',').map(Number);

        const gananciasBarChart = new Chart(ctxGanancias, {
            type: 'bar',
            data: {
                labels: labelsGanancias,
                datasets: [{
                    label: 'Ganancias',
                    data: dataGanancias,
                    backgroundColor: 'rgba(0, 77, 0, 0.2)', // Verde oscuro translúcido
                    borderColor: 'rgba(0, 77, 0, 1)', // Verde oscuro sólido
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Monto (en $)'
                        }
                    },
                    x: {
                        title: {
                            text: false  // Aquí eliminamos el título del eje X
                        }
                    }
                }
            }
        });
    }
});

// FIN DE GRAFICO DE GANANCIAS TOTALES

// GRAFICO DE CLIENTES CON TURNOS COMPLETADOS
document.addEventListener('DOMContentLoaded', function () {
    const canvas = document.getElementById('turnosBarChart');
    const ctx = canvas.getContext('2d');

    // Obtener las etiquetas y datos desde los atributos
    const labels = canvas.getAttribute('data-labels').split(',');
    const data = canvas.getAttribute('data-data').split(',').map(Number);

    const turnosBarChart = new Chart(ctx, {
        type: 'bar', // Gráfico de barras
        data: {
            labels: labels,
            datasets: [{
                label: 'Turnos Completados',
                data: data,
                backgroundColor: 'rgba(75, 192, 192, 0.2)', // Color de fondo
                borderColor: 'rgba(75, 192, 192, 1)', // Color del borde
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y', // Orienta el gráfico de barras horizontalmente
            scales: {
                x: {
                    beginAtZero: true, // Comienza desde cero en el eje X
                },
                y: {
                    beginAtZero: true, // Comienza desde cero en el eje Y
                }
            },
            plugins: {
                legend: {
                    position: 'bottom', // Ubica la leyenda debajo del gráfico
                },
                tooltip: {
                    callbacks: {
                        label: function (tooltipItem) {
                            let label = tooltipItem.label || '';
                            let value = tooltipItem.raw || 0;
                            return `${label}: ${value}`;
                        }
                    }
                }
            }
        }
    });
});

// FIN DE GRAFICO DE CLIENTES CON TURNOS COMPLETADOS

// GRAFICO DE PELUQUEROS CON TURNOS COMPLETADOS
document.addEventListener('DOMContentLoaded', function () {
    const canvasPeluqueros = document.getElementById('peluquerosBarChart');
    const ctxPeluqueros = canvasPeluqueros.getContext('2d');

    // Obtener las etiquetas y datos desde los atributos para peluqueros
    const labelsPeluqueros = canvasPeluqueros.getAttribute('data-labels').split(',');
    const dataPeluqueros = canvasPeluqueros.getAttribute('data-data').split(',').map(Number);

    const turnosBarChartPeluqueros = new Chart(ctxPeluqueros, {
        type: 'bar', // Gráfico de barras
        data: {
            labels: labelsPeluqueros,
            datasets: [{
                label: 'Turnos Completados',
                data: dataPeluqueros,
                backgroundColor: 'rgba(153, 102, 255, 0.2)',
                borderColor: 'rgba(153, 102, 255, 1)',
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y', // Orienta el gráfico de barras horizontalmente
            scales: {
                x: {
                    beginAtZero: true,
                },
                y: {
                    beginAtZero: true,
                }
            },
            plugins: {
                legend: {
                    position: 'bottom', // Ubica la leyenda debajo del gráfico
                },
                tooltip: {
                    callbacks: {
                        label: function (tooltipItem) {
                            let label = tooltipItem.label || '';
                            let value = tooltipItem.raw || 0;
                            return `${label}: ${value}`;
                        }
                    }
                }
            }
        }
    });
});

// FIN DE GRAFICO DE PELUQUEROS CON TURNOS COMPLETADOS

// GRAFICO DE SERVICIOS SOLICITADOS EN TURNOS COMPLETADOS
document.addEventListener('DOMContentLoaded', function () {
    const canvasServicios = document.getElementById('serviciosBarChart');
    const ctxServicios = canvasServicios.getContext('2d');

    const labelsServicios = canvasServicios.getAttribute('data-labels').split(',');
    const dataServicios = canvasServicios.getAttribute('data-data').split(',').map(Number);

    const turnosBarChartServicios = new Chart(ctxServicios, {
        type: 'bar', // Cambia el tipo a 'bar' para el gráfico de barras
        data: {
            labels: labelsServicios,
            datasets: [{
                label: 'Servicios Solicitados',
                data: dataServicios,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.8)', // Rojo
                    'rgba(54, 162, 235, 0.8)', // Azul
                    'rgba(255, 206, 86, 0.8)', // Amarillo
                    'rgba(75, 192, 192, 0.8)', // Verde
                    'rgba(153, 102, 255, 0.8)', // Morado
                    'rgba(255, 159, 64, 0.8)', // Naranja
                    // Agrega más colores si tienes más categorías
                ],
                borderColor: 'rgba(255, 255, 255, 1)', // Bordes blancos
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y', // Orienta el gráfico de barras horizontalmente
            scales: {
                x: {
                    beginAtZero: true,
                },
                y: {
                    beginAtZero: true,
                }
            },
            plugins: {
                legend: {
                    position: 'bottom', // Ubica la leyenda debajo del gráfico
                },
                tooltip: {
                    callbacks: {
                        label: function (tooltipItem) {
                            let label = tooltipItem.label || '';
                            let value = tooltipItem.raw || 0;
                            return `${label}: ${value}`;
                        }
                    }
                }
            }
        }
    });
});
// FIN DE GRAFICO DE SERVICIOS SOLICITADOS EN TURNOS COMPLETADOS


// CALCULAR EL TOTAL DE LOS SERVICIOS SELECCIONADOS
document.addEventListener('DOMContentLoaded', function() {
    const checkboxes = document.querySelectorAll('input[name="servicios"]:checked, input[name="servicios"]');
    const totalPrecioElement = document.getElementById('total-precio');
    
    function actualizarTotal() {
        let total = 0;
        checkboxes.forEach(checkbox => {
            if (checkbox.checked) {
                const label = checkbox.parentElement.textContent.trim();
                const precioMatch = label.match(/\$\d+/);
                if (precioMatch) {
                    const precioStr = precioMatch[0].replace('$', '');
                    const precio = parseFloat(precioStr);
                    if (!isNaN(precio)) {
                        total += precio;
                    }
                }
            }
        });
        totalPrecioElement.textContent = `$${total.toFixed(2)}`;
    }
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', actualizarTotal);
    });
    actualizarTotal();
});

// FIN CALCULAR EL TOTAL DE LOS SERVICIOS SELECCIONADOS


// USUARIO REGISTRADO CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successRegistedUser')) {
        Swal.fire({
            icon: 'success',
            title: 'Registro Exitoso',
            text: 'Tu registro ha sido completado con éxito. Verifica tu correo electronico para activar tu cuenta.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE USUARIO REGISTRADO CON EXITO

// ALTA DE USUARIO CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successLoudUser')) {
        Swal.fire({
            icon: 'success',
            title: 'Alta Exitosa',
            text: 'El usuario se ha dado de alta exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE ALTA DE USUARIO CON EXITO

// EDITAR USUARIO CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successEditUser')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'El usuario ha sido actualizado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE EDITAR USUARIO CON EXITO

//CAMBIO DE CONTRASEÑA CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successChangedPassword')) {
        Swal.fire({
            icon: 'success',
            title: 'Cambio de Contraseña Exitoso',
            text: 'Tu contraseña ha sido cambiada exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE CAMBIO DE CONTRASEÑA CON EXITO

// ALTA DE CATEGORIA EXITOSO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successLoudCategory')) {
        Swal.fire({
            icon: 'success',
            title: 'Alta Exitosa',
            text: 'La categoria se ha dado de alta exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE ALTA DE CATEGORIA EXITOSO

// EDITAR CATEGORIA CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successEditCategory')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'La categoria ha sido actualizada exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE EDITAR CATEGORIA CON EXITO

// ALTA SERVICIO CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successLoudService')) {
        Swal.fire({
            icon: 'success',
            title: 'Alta Exitosa',
            text: 'El servicio se ha dado de alta exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN ALTA SERVICIO CON EXITO

// EDICION SERVICIO CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successEditService')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'El servicio ha sido actualizado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN EDICION SERVICIO EXITOSA CON EXITO

// ALTA DE TURNO EXITOSO (ADMINISTRADOR, PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successLoudShift')) {
        Swal.fire({
            icon: 'success',
            title: 'Alta Exitosa',
            text: 'El turno se ha dado de alta exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE ALTA DE TURNO EXITOSO (ADMINISTRADOR, PELUQUERO)

// EDICION DE TURNO EXITOSO (ADMINISTRADOR, PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successEditShift')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'El turno ha sido actualizado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE EDICION DE TURNO EXITOSO (ADMINISTRADOR, PELUQUERO)

// ELIMINAR TURNO CON EXITO (ADMINISTRADOR, PELUQUERO)
function confirmDeleteShift(button) {
    Swal.fire({
        title: '¿Estás seguro que queres cancelar este turno?',
        text: '¡No podrás revertir esto!',
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#3085d6',
        cancelButtonColor: '#d33',
        cancelButtonText: 'Cancelar',
        confirmButtonText: 'Sí, Cancelarlo!'
    }).then((result) => {
        if (result.isConfirmed) {
            // Encuentra el formulario padre y envíalo
            const form = button.closest('form');
            form.submit();
        }
    });
}

// Mostrar mensajes de éxito después de la eliminación
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successDeleteShift')) {
        Swal.fire({
            icon: 'success',
            title: '¡Cancelado!',
            text: 'El turno ha sido cancelado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE ELIMINAR TURNO CON EXITO (ADMINISTRADOR, PELUQUERO)

// ALTA DE TURNO EXITOSO (CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successLoudMyShift')) {
        Swal.fire({
            icon: 'success',
            title: 'Alta Exitosa',
            text: 'Tu turno se ha dado de alta exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE ALTA DE TURNO EXITOSO (CLIENTE)

// EDICION DE TURNO EXITOSO (CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successEditMyShift')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'Tu turno ha sido actualizado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE EDICION DE TURNO EXITOSO (CLIENTE)

// ELIMINAR TURNO CON EXITO (CLIENTE)
function confirmDeleteMyShift(button) {
    Swal.fire({
        title: '¿Estás seguro que queres cancelar este turno?',
        text: '¡No podrás revertir esto!',
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#3085d6',
        cancelButtonColor: '#d33',
        cancelButtonText: 'Cancelar',
        confirmButtonText: 'Sí, cancelarlo!'
    }).then((result) => {
        if (result.isConfirmed) {
            // Encuentra el formulario padre y envíalo
            const form = button.closest('form');
            form.submit();
        }
    });
}

// Mostrar mensajes de éxito después de la eliminación
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successDeleteMyShift')) {
        Swal.fire({
            icon: 'success',
            title: '¡Cancelado!',
            text: 'Tu turno ha sido cancelado exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE ELIMINAR TURNO CON EXITO (CLIENTE)

// ENVIO DE MENSAJE EXITOSO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successSendMessage')) {
        Swal.fire({
            icon: 'success',
            title: 'Mensaje Enviado',
            text: 'Tu mensaje fue enviado con exito.',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE ENVIO DE MENSAJE EXITOSO

// ENVIO DE MENSAJE EXITOSO PARA RESTABLECER CONTRASEÑA
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successSendLink')) {
        Swal.fire({
            icon: 'success',
            title: 'Mensaje enviado',
            text: 'Se ha enviado un correo electrónico con instrucciones para restablecer la contraseña',
            confirmButtonText: 'Aceptar'
        });
    }
});

// FIN DE ENVIO DE MENSAJE EXITOSO PARA RESTABELECER CONTRASEÑA

// MENSAJE DE SE RESTABLECIO LA CONTRASEÑA CON EXITO
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successUploadPassword')) {
        Swal.fire({
            icon: 'success',
            title: 'Mensaje enviado',
            text: 'La contraseña se ha cambiado exitosamente',
            confirmButtonText: 'Aceptar'
        });
    }

    // MENSAJE DE ERROR AL RESTABLECER LA CONTRASEÑA
    if (urlParams.has('errorToken')) {
        Swal.fire({
            icon: 'error',
            title: 'Error al restablecer la contraseña',
            text: 'Token inválido o usuario no encontrado.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE MENSAJE DE ERROR AL RESTABLECER LA CONTRASEÑA

// FIN DE SE RESTABLECIO LA CONTRASEÑA CON EXITO

// DATOS PERSONALES EXITOSO (CLIENTE, PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successDataPersonal')) {
        Swal.fire({
            icon: 'success',
            title: 'Actualización Exitosa',
            text: 'Tus datos han sido actualizados exitosamente.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE DATOS PERSONALES EXITOSO (CLIENTE, PELUQUERO)

// CUENTA ACTIVADA CON EXITO (CLIENTE, PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('successActivated')) {
        Swal.fire({
            icon: 'success',
            title: 'Activacion Exitosa!',
            text: 'Tu cuenta fue activada con exito, ya puedes iniciar sesion.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE CUENTA ACTIVADA CON EXITO (CLIENTE)

// TOKEN NO VALIDO AL ACTIVAR CUENTA (CLIENTE, PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorActivated')) {
        Swal.fire({
            icon: 'error',
            title: 'Error al activar cuenta',
            text: 'Token no valido o usuario no encontrado.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE TOKEN NO VALIDO AL ACTIVAR CUENTA (CLIENTE)

// TURNO EXISTENTE ALTA ERROR(CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorShiftExist')) {
        Swal.fire({
            icon: 'error',
            title: 'Turno Existente',
            text: 'Ya tienes un turno asignado para esa fecha y hora.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE TURNO EXISTENTE ALTA  ERROR (CLIENTE)

// TURNO EXISTENTE EDICION ERROR(CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorShiftEditExist')) {
        Swal.fire({
            icon: 'error',
            title: 'Turno Existente',
            text: 'Ya tienes un turno asignado para esa fecha y hora.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE TURNO EXISTENTE EDICION ERROR (CLIENTE)

// TURNO EXISTENTE EDICION ERROR (ADMINISTRADOR,PELUQUERO)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorTurnEditExist')) {
        Swal.fire({
            icon: 'error',
            title: 'Turno Existente',
            text: 'El cliente ya tiene un turno asignado para esa fecha y hora.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE TURNO EXISTENTE EDICION ERROR (ADMINISTRADOR,PELUQUERO)

// USUARIO O CONTRASEÑA INCORRECTOS ERROR (ADMINISTRADOR,PELUQUERO, CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorUserOrPasswordIncorrect')) {
        Swal.fire({
            icon: 'error',
            title: 'Usuario o Contraseña Incorrectos',
            text: 'Por favor introduzca un nombre de usuario y una contraseña correctos. Tenga en cuenta que ambos campos son sensibles a mayúsculas/minúsculas.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE USUARIO O CONTRASEÑA INCORRECTOS ERROR (ADMINISTRADOR,PELUQUERO, CLIENTE)

// CUENTA DE USUARIO INACTIVA ERROR (ADMINISTRADOR,PELUQUERO, CLIENTE)
document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('errorInactiveAccount')) {
        Swal.fire({
            icon: 'error',
            title: 'Cuenta Inactiva',
            text: 'Tu cuenta está inactiva. Contacta al administrador para más detalles.',
            confirmButtonText: 'Aceptar'
        });
    }
});
// FIN DE CUENTA DE USUARIO INACTIVA ERROR (ADMINISTRADOR,PELUQUERO, CLIENTE)
//-------------------------------------------------------------------------------------------------------


// PARA BUSQUEDA Y PAGINACION
const rowsPerPage = 5;
let visibleRows = [];

function filterTable() {
    const input = document.getElementById('searchInput');
    const filter = input.value.toLowerCase();
    const table = document.getElementById('userTable');
    const rows = Array.from(table.getElementsByTagName('tr')).slice(1); // Excluye el encabezado

    visibleRows = rows.filter(row => {
        const cells = row.getElementsByTagName('td');
        return Array.from(cells).some(cell => cell.textContent.toLowerCase().includes(filter));
    });

    const pageCount = Math.ceil(visibleRows.length / rowsPerPage);
    updatePagination(pageCount);
    showPage(1); // Muestra la primera página por defecto
}

function updatePagination(pageCount) {
    const pagination = document.getElementById('pagination');
    pagination.innerHTML = ''; // Limpia la paginación existente

    for (let i = 1; i <= pageCount; i++) {
        const li = document.createElement('li');
        li.className = 'page-item';
        const a = document.createElement('a');
        a.className = 'page-link';
        a.href = '#';
        a.innerText = i;
        a.onclick = function() {
            showPage(i);
        };
        li.appendChild(a);
        pagination.appendChild(li);
    }
    setActivePage(1); // Establece la primera página como activa por defecto
}

function showPage(pageNumber) {
    const start = (pageNumber - 1) * rowsPerPage;
    const end = start + rowsPerPage;

    const rows = Array.from(document.getElementById('userTable').getElementsByTagName('tr')).slice(1); // Excluye el encabezado

    // Ocultar todas las filas
    rows.forEach(row => row.style.display = 'none');

    // Mostrar filas de la página actual
    visibleRows.forEach((row, index) => {
        if (index >= start && index < end) {
            row.style.display = '';
        }
    });

    setActivePage(pageNumber); // Actualiza la página activa
}

function setActivePage(pageNumber) {
    const paginationItems = document.querySelectorAll('#pagination .page-item');
    paginationItems.forEach((item, index) => {
        if (index + 1 === pageNumber) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
}

// Llama a filterTable() solo cuando se realiza una búsqueda
document.getElementById('searchInput').addEventListener('input', filterTable);

// Inicializa la tabla al cargar la página
document.addEventListener('DOMContentLoaded', function() {
    filterTable();
});

// FIN BUSQUEDA Y PAGINACION