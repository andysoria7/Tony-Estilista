// GEOLOCALIZACION PARA LA EDICION

// Esperar hasta que la página se haya cargado completamente
document.addEventListener('DOMContentLoaded', function() {
    // Obtener latitud y longitud almacenadas
    var lat = parseFloat(document.getElementById('id_latitud').value) || 0;
    var lon = parseFloat(document.getElementById('id_longitud').value) || 0;

    // Verificar si hay coordenadas guardadas
    var isLocationSet = lat !== 0 && lon !== 0;

    // Inicializar el mapa con las coordenadas guardadas o una vista predeterminada
    var map = L.map('map').setView([lat, lon], isLocationSet ? 15 : 2);

    // Añadir el mapa base de OpenStreetMap
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // Añadir un marcador si hay una ubicación guardada
    if (isLocationSet) {
        L.marker([lat, lon]).addTo(map).bindPopup("Ubicación del usuario").openPopup();
    }
});

// FIN DE GEOLOCALIZACION PARA LA EDICION