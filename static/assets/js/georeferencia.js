document.addEventListener('DOMContentLoaded', function() {
    // Inicializar el mapa centrado en una ubicación predeterminada
    var map = L.map('map').setView([-28.468491, -65.781300], 13); // Cambia a las coordenadas de la peluquería

    // Añadir el mapa base de OpenStreetMap
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // Obtener las ubicaciones desde el contexto usando json_script
    var ubicaciones = JSON.parse(document.getElementById('ubicaciones-json').textContent);
    console.log(ubicaciones); // Verifica el contenido de ubicaciones

    // Crear un grupo para los marcadores
    var group = L.featureGroup().addTo(map); // Añadir el grupo al mapa

    // Añadir un marcador para cada ubicación de cliente
    ubicaciones.forEach(function(usuario) {
        var marker = L.marker([usuario.latitud, usuario.longitud]).addTo(group); // Añadir al grupo
        marker.bindPopup("Nombre: " + usuario.nombre + "<br>Apellido: " + usuario.apellido + "<br>DNI: " + usuario.dni + "<br>Fecha de Nacimiento: " + usuario.fecha_nacimiento +   "<br>Nombre de Usuario: " + usuario.nombre_usuario + "<br>Email: " + usuario.email + "<br>Género: " + usuario.genero + "<br>Teléfono/Celular: " + usuario.telefono); // Popup al hacer click
    });

    // Añadir marcador para la peluquería de forma estática
    var peluqueriaLatitud = -28.468491;  // Coordenadas de la peluquería
    var peluqueriaLongitud = -65.781300; // Coordenadas de la peluquería

    // Crear un icono de ubicación rojo para la peluquería
    var peluqueriaIcon = L.icon({
        iconUrl: 'https://cdn-icons-png.flaticon.com/512/684/684908.png', // URL del icono rojo
        iconSize: [30, 40], // Ajusta el tamaño del icono según sea necesario
        iconAnchor: [15, 40], // Punto del icono que corresponde a la ubicación del marcador
        popupAnchor: [1, -34] // Punto desde el cual se abre el popup respecto al icono
    });

    // Añadir el marcador de la peluquería al grupo
    var peluqueriaMarker = L.marker([peluqueriaLatitud, peluqueriaLongitud], { icon: peluqueriaIcon }).addTo(group);
    peluqueriaMarker.bindPopup("Tony Estilista", {
        offset: [10, -20] // Ajustar el popup 10 píxeles a la derecha y 20 píxeles hacia arriba
    });

    // Ajustar el mapa para mostrar todos los marcadores
    map.fitBounds(group.getBounds());
});