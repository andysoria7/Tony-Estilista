// GEOLOCALIZACION PARA EL REGISTRO Y MIS DATOS PERSONALES

// Esperar hasta que la página se haya cargado completamente
document.addEventListener('DOMContentLoaded', function() {
    // Inicializar el mapa en una ubicación por defecto
    var map = L.map('map').setView([0, 0], 2); // [lat, lon], zoom inicial

    // Añadir un mapa base de OpenStreetMap
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 18,
        attribution: '© OpenStreetMap'
    }).addTo(map);

    // Variable para el marcador de ubicación
    var marker;

    // Verificar si el navegador soporta geolocalización
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            var lat = position.coords.latitude;
            var lon = position.coords.longitude;

            // Actualizar la vista del mapa a la ubicación actual
            map.setView([lat, lon], 15);

            // Añadir el marcador en la ubicación actual
            marker = L.marker([lat, lon]).addTo(map)
                .bindPopup("Estás aquí").openPopup();

            // Llenar los campos de latitud y longitud en el formulario
            document.getElementById('id_latitud').value = lat;
            document.getElementById('id_longitud').value = lon;
        });
    } else {
        alert("Tu navegador no soporta geolocalización");
    }

    // Habilitar el mapa para que el usuario también pueda hacer clic y mover el marcador
    //map.on('click', function(e) {
        //var lat = e.latlng.lat;
        //var lon = e.latlng.lng;

        //if (marker) {
            //map.removeLayer(marker); // Eliminar marcador anterior
        //}

        // Añadir un nuevo marcador donde el usuario hizo clic
        //marker = L.marker([lat, lon]).addTo(map)
            //.bindPopup("Nueva ubicación").openPopup();

        // Actualizar los campos de latitud y longitud
        //document.getElementById('id_latitud').value = lat;
        //document.getElementById('id_longitud').value = lon;
    //});
});

// FIN GEOLOCALIZACION PARA EL REGISTRO Y MIS DATOS PERSONALES