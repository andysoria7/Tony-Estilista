// GEOLOCALIZACION PARA EL ALTA

// Inicializa el mapa
const map = L.map('map').setView([-34.6037, -58.3816], 13); // Ejemplo: Buenos Aires
        
// Carga la capa de mapa
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
}).addTo(map);

// Inicializa un marcador
let marker;

// Función para centrar el mapa y colocar el marcador
function setLocation(lat, lon) {
    map.setView([lat, lon], 13);
    
    // Si ya hay un marcador, lo actualiza; si no, lo crea
    if (marker) {
        marker.setLatLng([lat, lon]);
    } else {
        marker = L.marker([lat, lon]).addTo(map);
    }

    // Guarda la latitud y longitud en los campos del formulario
    document.getElementById('id_latitud').value = lat; // Asegúrate de que este ID coincide con el del campo latitud
    document.getElementById('id_longitud').value = lon; // Asegúrate de que este ID coincide con el del campo longitud
}

// Inicializa el control de geocodificación
const geocoder = L.Control.geocoder({
    defaultMarkGeocode: false
}).addTo(map);

// Evento de búsqueda
geocoder.on('markgeocode', function(e) {
    const bbox = e.geocode.bbox;
    const lat = e.geocode.center.lat;
    const lon = e.geocode.center.lng;

    // Centra el mapa y coloca el marcador
    setLocation(lat, lon);

    // Opcional: Ajustar la vista del mapa al bounding box de la búsqueda
    map.fitBounds(bbox);
});

// Agregar el control al mapa
geocoder.addTo(map);

 // Habilitar el mapa para que el usuario también pueda hacer clic y mover el marcador
    map.on('click', function(e) {
        var lat = e.latlng.lat;
        var lon = e.latlng.lng;

        if (marker) {
            map.removeLayer(marker); // Eliminar marcador anterior
        }

        //Añadir un nuevo marcador donde el usuario hizo clic
        marker = L.marker([lat, lon]).addTo(map)
            .bindPopup("Nueva ubicación").openPopup();

        //Actualizar los campos de latitud y longitud
        document.getElementById('id_latitud').value = lat;
        document.getElementById('id_longitud').value = lon;
    });

// FIN DE GEOLOCALIZACION PARA EL ALTA