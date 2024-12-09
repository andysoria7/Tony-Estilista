// Script para generar PDF de ganancias, peluqueros, clientes y servicios
document.getElementById('btn-generar-pdf').addEventListener('click', function () {
    // Verifica si existe el canvas de ganancias
    const canvasGanancias = document.getElementById('gananciasBarChart');

    if (canvasGanancias) {
        generarPdfGanancias(canvasGanancias);
    } else {
        // Si no existe el canvas de ganancias, verifica el de peluqueros
        const canvasPeluqueros = document.getElementById('peluquerosBarChart');

        if (canvasPeluqueros) {
            generarPdfPeluqueros(canvasPeluqueros);
        } else {
            // Si no existe el de ganancias ni el de peluqueros, verifica el de clientes
            const canvasClientes = document.getElementById('turnosBarChart');
            if (canvasClientes) {
                generarPdfClientes(canvasClientes);
            } else {
                // Si no existe el de ganancias, peluqueros ni clientes, verifica el de servicios
                const canvasServicios = document.getElementById('serviciosBarChart');
                if (canvasServicios) {
                    generarPdfServicios(canvasServicios);
                }
            }
        }
    }
});

// Función para generar el PDF de ganancias
function generarPdfGanancias(canvas) {
    const generadoPor = canvas.dataset.generadoPor; // Obtener el nombre del usuario
    const fechaGeneracion = new Date().toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' }); // Fecha de generación de PDF
    const turnosLabels = canvas.dataset.turnosLabels.split(','); // Obtener los nombres de los peluqueros
    const turnosData = canvas.dataset.turnosData.split(','); // Obtener los precios de los turnos
    const turnosFechas = canvas.dataset.turnosFechas.split(','); // Obtener las fechas de los turnos
    const turnosServicios = canvas.dataset.turnosServicios ? canvas.dataset.turnosServicios.split(';') : []; // Manejar caso de servicios vacíos o ausentes
    
    console.log(turnosServicios); // Verifica que los servicios estén siendo leídos correctamente

    html2canvas(canvas).then(canvas => {
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF();
        const imgData = canvas.toDataURL('image/png');
        const pageHeight = pdf.internal.pageSize.height;

        pdf.addImage(imgData, 'PNG', 10, 10, 190, 80);
        pdf.setFontSize(16);
        pdf.text("Estadísticas de Ganancias", 10, 100);
        pdf.text(`${document.getElementById('total_ganancias').innerText}`, 10, 110);

        // Agregar una tabla con los detalles de cada turno, incluyendo la fecha y los servicios
        const headers = [["Cliente", "Fecha", "Servicios", "Precio"]]; // Encabezados de la tabla, ahora incluye "Servicios"
        
        // Separamos los servicios correctamente para cada turno
        const tableData = turnosLabels.map((label, index) => [
            label.trim(),  // Cliente
            turnosFechas[index],  // Fecha del turno
            turnosServicios[index] ? turnosServicios[index].split(';').join(', ') : 'No hay servicios',  // Servicios, separados por coma
            turnosData[index]  // Precio unitario
        ]);

        pdf.autoTable({
            head: headers,
            body: tableData,
            startY: 120, // Posición inicial de la tabla
            theme: 'grid', // Estilo de tabla (puedes cambiar a 'plain' o 'striped')
            styles: { fontSize: 10 }, // Tamaño de fuente de la tabla
            headStyles: { 
                fillColor: [0, 122, 204], // Color de fondo del encabezado
                halign: 'center' // Alinear los encabezados de la tabla al centro
            },
            margin: { left: 10, right: 10 },
            columnStyles: {
                1: { halign: 'center' }, // Alinear la fecha al centro
                2: { halign: 'center' }, // Alinear los servicios al centro
                3: { halign: 'right' } // Alinear los precios a la derecha (cuarta columna)
            },
        });

        // Pie de página con número de página en la última página
        const finalY = pdf.lastAutoTable.finalY || 120; // Obtener la última posición Y de la tabla
        pdf.text(`Generado por: ${generadoPor || "Desconocido"}`, 10, pageHeight - 30);
        pdf.text(`Fecha de generación: ${fechaGeneracion}`, 10, pageHeight - 20);
        pdf.text(`Página ${pdf.internal.getNumberOfPages()}`, 180, pageHeight - 20);

        pdf.save('ganancias_detalle_turnos.pdf');
    });
}
// Función para generar el PDF de peluqueros
function generarPdfPeluqueros(canvas) {
    const dataLabels = canvas.dataset.labels.split(',');
    const dataData = canvas.dataset.data.split(',');
    const generadoPor = canvas.dataset.generadoPor; // Obtener el nombre del usuario
    const fechaGeneracion = new Date().toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' }); // Fecha de generación de PDF

    html2canvas(canvas).then(canvas => {
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF();
        const imgData = canvas.toDataURL('image/png');

        // Agregar imagen del canvas
        pdf.addImage(imgData, 'PNG', 10, 10, 190, 80);

        // Título principal
        pdf.setFontSize(16);
        pdf.text("Estadísticas de Peluqueros", 10, 100);

        // Total de peluqueros
        const totalPeluqueros = dataLabels.length; // Contar los peluqueros
        pdf.setFontSize(12);
        pdf.text(`Total de Peluqueros: ${totalPeluqueros}`, 10, 110);

        // Tabla de peluqueros
        const headers = [["Peluquero", "Turnos Completados"]];
        const tableData = dataLabels.map((nombre, index) => [nombre.trim(), dataData[index]]);

        pdf.autoTable({
            head: headers,
            body: tableData,
            startY: 120, // Posición inicial de la tabla
            theme: 'grid', // Estilo de tabla (puedes cambiar a 'plain' o 'striped')
            styles: { fontSize: 10 }, // Tamaño de fuente de la tabla
            headStyles: { fillColor: [0, 122, 204] }, // Color de encabezado
            margin: { left: 10, right: 10 },
            columnStyles: {
                1: { halign: 'right' } // Alinear números en la columna 1 a la derecha
            },
        });

        // Pie de página
        const pageHeight = pdf.internal.pageSize.height;
        const finalY = pdf.lastAutoTable.finalY || 120; // Obtener la última posición Y de la tabla

        pdf.text(`Generado por: ${generadoPor || "Desconocido"}`, 10, pageHeight - 30);
        pdf.text(`Fecha de generación: ${fechaGeneracion}`, 10, pageHeight - 20);
        pdf.text(`Página ${pdf.internal.getNumberOfPages()}`, 180, pageHeight - 20);

        pdf.save('estadisticas_peluqueros.pdf');
    });
}

// Función para generar el PDF de clientes
function generarPdfClientes(canvas) {
    const dataLabels = canvas.dataset.labels.split(',');
    const dataData = canvas.dataset.data.split(',');
    const generadoPor = canvas.dataset.generadoPor; // Obtener el nombre del usuario
    const fechaGeneracion = new Date().toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' }); // Fecha de generación de PDF

    html2canvas(canvas).then(canvas => {
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF();
        const imgData = canvas.toDataURL('image/png');

        // Agregar imagen del canvas
        pdf.addImage(imgData, 'PNG', 10, 10, 190, 80);

        // Título principal
        pdf.setFontSize(16);
        pdf.text("Estadísticas de Clientes", 10, 100);

        // Total de clientes
        const totalClientes = dataLabels.length; // Contar los clientes
        pdf.setFontSize(12);
        pdf.text(`Total de Clientes: ${totalClientes}`, 10, 110);

        // Tabla de clientes
        const headers = [["Cliente", "Turnos Completados"]];
        const tableData = dataLabels.map((nombre, index) => [nombre.trim(), dataData[index]]);

        pdf.autoTable({
            head: headers,
            body: tableData,
            startY: 120, // Posición inicial de la tabla
            theme: 'grid', // Estilo de tabla
            styles: { fontSize: 10 }, // Tamaño de fuente de la tabla
            headStyles: { fillColor: [0, 122, 204] }, // Color de encabezado
            margin: { left: 10, right: 10 },
            columnStyles: {
                1: { halign: 'right' } // Alinear números a la derecha
            },
        });

        // Pie de página
        const pageHeight = pdf.internal.pageSize.height;
        const finalY = pdf.lastAutoTable.finalY || 120; // Última posición Y de la tabla

        pdf.text(`Generado por: ${generadoPor || "Desconocido"}`, 10, pageHeight - 30);
        pdf.text(`Fecha de generación: ${fechaGeneracion}`, 10, pageHeight - 20);
        pdf.text(`Página ${pdf.internal.getNumberOfPages()}`, 180, pageHeight - 20);

        pdf.save('estadisticas_clientes.pdf');
    });
}


// Función para generar el PDF de servicios
function generarPdfServicios(canvas) {
    const dataLabels = canvas.dataset.labels.split(',');
    const dataData = canvas.dataset.data.split(',');
    const generadoPor = canvas.dataset.generadoPor; // Obtener el nombre del usuario
    const fechaGeneracion = new Date().toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' }); // Fecha de generación de PDF

    html2canvas(canvas).then(canvas => {
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF();
        const imgData = canvas.toDataURL('image/png');

        // Agregar imagen del canvas
        pdf.addImage(imgData, 'PNG', 10, 10, 190, 80);

        // Título principal
        pdf.setFontSize(16);
        pdf.text("Estadísticas de Servicios", 10, 100);

        // Total de servicios
        const totalServicios = dataLabels.length; // Contar los servicios
        pdf.setFontSize(12);
        pdf.text(`Total de Servicios: ${totalServicios}`, 10, 110);

        // Tabla de servicios
        const headers = [["Servicio", "Cantidad Solicitada"]];
        const tableData = dataLabels.map((nombre, index) => [nombre.trim(), dataData[index]]);

        pdf.autoTable({
            head: headers,
            body: tableData,
            startY: 120, // Posición inicial de la tabla
            theme: 'grid', // Estilo de tabla
            styles: { fontSize: 10 }, // Tamaño de fuente de la tabla
            headStyles: { fillColor: [0, 122, 204] }, // Color de encabezado
            margin: { left: 10, right: 10 },
            columnStyles: {
                1: { halign: 'right' } // Alinear números a la derecha
            },
        });

        // Pie de página
        const pageHeight = pdf.internal.pageSize.height;
        const finalY = pdf.lastAutoTable.finalY || 120; // Última posición Y de la tabla

        pdf.text(`Generado por: ${generadoPor || "Desconocido"}`, 10, pageHeight - 30);
        pdf.text(`Fecha de generación: ${fechaGeneracion}`, 10, pageHeight - 20);
        pdf.text(`Página ${pdf.internal.getNumberOfPages()}`, 180, pageHeight - 20);

        pdf.save('estadisticas_servicios.pdf');
    });
}
