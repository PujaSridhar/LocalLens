import { useEffect, useRef } from "react";
import L from "leaflet";

const ICON_HTML = (index) => `
  <div class="map-marker-shell">
    <span class="map-marker-index">${index + 1}</span>
  </div>
`;

function buildMapIcon(index) {
  return L.divIcon({
    className: "map-marker-wrapper",
    html: ICON_HTML(index),
    iconSize: [34, 34],
    iconAnchor: [17, 17],
  });
}

export function MapView({ venues, city }) {
  const mapElementRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const layerRef = useRef(null);

  useEffect(() => {
    if (!mapElementRef.current || mapInstanceRef.current) {
      return undefined;
    }

    const map = L.map(mapElementRef.current, {
      zoomControl: false,
      scrollWheelZoom: true,
      attributionControl: false,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
    }).addTo(map);

    L.control
      .zoom({
        position: "bottomright",
      })
      .addTo(map);

    mapInstanceRef.current = map;
    layerRef.current = L.layerGroup().addTo(map);

    return () => {
      map.remove();
      mapInstanceRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapInstanceRef.current;
    const markerLayer = layerRef.current;

    if (!map || !markerLayer) {
      return;
    }

    markerLayer.clearLayers();

    const validVenues = venues.filter(
      (venue) => Number.isFinite(venue.lat) && Number.isFinite(venue.lng) && (venue.lat !== 0 || venue.lng !== 0)
    );

    if (!validVenues.length) {
      map.setView([20, 0], 2);
      return;
    }

    const bounds = [];
    validVenues.forEach((venue, index) => {
      const marker = L.marker([venue.lat, venue.lng], {
        icon: buildMapIcon(index),
      }).bindPopup(`
        <div class="leaflet-popup-card">
          <strong>${venue.name}</strong>
          <span>${venue.neighborhood}</span>
          <p>${venue.address}</p>
        </div>
      `);

      marker.addTo(markerLayer);
      bounds.push([venue.lat, venue.lng]);
    });

    if (bounds.length === 1) {
      map.setView(bounds[0], 14);
    } else {
      map.fitBounds(bounds, {
        padding: [36, 36],
      });
    }
  }, [venues]);

  return (
    <section className="map-card">
      <div className="map-heading">
        <p className="eyebrow">City View</p>
        <h3>Where your shortlist lands</h3>
        <p className="map-subtitle">Live venue coordinates across {city || "the city"}.</p>
      </div>
      <div className="map-frame">
        <div className="map-surface" ref={mapElementRef} />
        <div className="map-legend">
          {venues.map((venue, index) => (
            <div className="map-legend-item" key={venue.id}>
              <span>{index + 1}</span>
              <div>
                <strong>{venue.name}</strong>
                <p>{venue.neighborhood}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
