// © 2026 Valentina Ramos Muñoz y Sofía Valentina Valencia López. Todos los derechos reservados.
// Dibujo de rutas compartido por Resultados y Comparación.

function crearMapa(id) {
  const mapa = L.map(id, { scrollWheelZoom: false });
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    maxZoom: 18,
  }).addTo(mapa);
  return mapa;
}

// Dibuja las rutas en "grupo" y devuelve los puntos para ajustar la vista.
function dibujarRutas(grupo, rutas, colores, titulo, corte) {
  const puntos = [];
  const kg = n => n.toLocaleString('es-CO') + ' kg';

  for (const [vid, ruta] of Object.entries(rutas)) {
    const color = colores[vid] ?? '#51606d';
    // Con OSRM se dibuja la carretera; con la fórmula, líneas rectas entre paradas.
    const linea = ruta.geometria && ruta.geometria.coordinates
      ? ruta.geometria.coordinates.map(c => [c[1], c[0]])
      : ruta.paradas.map(p => [p.lat, p.lon]);
    linea.forEach(p => puntos.push(p));

    L.polyline(linea, { color, weight: 4, opacity: .85, dashArray: corte || null })
      .bindPopup(`${titulo} · Vehículo ${vid}`).addTo(grupo);

    ruta.paradas.forEach((p, i) => {
      const planta = p.nodo === 'Planta';
      if (planta && i > 0) return;
      const html = planta
        ? '<span class="pin pin-planta"><i class="bi bi-building-fill"></i></span>'
        : `<span class="pin" style="background:${color}">${i}</span>`;
      const lado = planta ? 30 : 24;
      L.marker([p.lat, p.lon], {
        title: planta ? 'Planta' : `${i}. ${p.nombre}`,
        zIndexOffset: planta ? 900 : 500,
        icon: L.divIcon({ html, className: '', iconSize: [lado, lado], iconAnchor: [lado / 2, lado / 2] }),
      }).bindPopup(planta
        ? `<strong>Planta de ${p.ciudad}</strong><br>Salida y regreso de los vehículos`
        : `<strong>${p.nombre}</strong><br>${p.ciudad}<br>Entrega: ${kg(p.demanda)}<br>${titulo} · Vehículo ${vid} · Parada ${i}`
      ).addTo(grupo);
    });
  }
  return puntos;
}
