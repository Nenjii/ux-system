---
name: ux-maps
description: Render maps and GeoJSON in the signature style — markers, clusters, choropleths, routes, and a geotag picker — on a signature basemap (light by default, dark variant available). Use when building anything with a map, location, geotagging, GPS, coordinates, PostGIS data, or GeoJSON, or when a showcase/demo needs a map beat. Locks the library choice (MapLibre GL default, Leaflet for simple) so there's nothing to re-research. Pairs with ux-foundations for tokens.
---

# Maps & GeoJSON

A map should look like the rest of the product: signature basemap (light default), one accent for the data,
borders not glow, labels quiet. This skill locks the library and ships a signature MapLibre style
(`assets/twp-map-style.json`) so a map drops in already themed. Relevant to geotagged apps,
PostGIS-backed systems, and a showcase map beat.

## Pick the library (decided — don't re-research)
| Need | Use | License |
|---|---|---|
| Vector/GL maps, custom styling, choropleths, smooth zoom, the default | **MapLibre GL JS** | BSD-3, fully open, **no API key** |
| Dead-simple markers on a raster map, tiny footprint | **Leaflet** | BSD-2, open |
| — avoid for this stack — | ~~Mapbox GL JS v2+~~ | **proprietary**: requires a Mapbox account + token + has usage limits. Don't reach for it when MapLibre is the open fork that does the same job. |
**Tiles with no key:** OpenFreeMap (hosted vector, free) — used in the shipped style. For offline,
self-hosting, or PostGIS-fed tiles, serve **Protomaps `.pmtiles`** or your own vector tiles and
point the style's `basemap` source at them.

## The signature basemap
`assets/twp-map-style.json` is a MapLibre style: `#FFFFFF` canvas, muted water/land/roads, quiet
grey labels with a light halo, and signature-accent overlays already wired for a GeoJSON source
called `features`. Load it and feed your data:
```js
import maplibregl from "maplibre-gl";
const map = new maplibregl.Map({ container: "map", style: "/twp/twp-map-style.json", center: [121.73, 17.61], zoom: 11 }); // Tuguegarao
map.on("load", () => map.getSource("features").setData(myGeoJSON));
```
Colors mirror `--twp-*`; edit the JSON or bind to CSS vars. Keep **one accent** on the data; the
basemap stays grey so the data reads.

## Patterns
- **Points / markers:** a circle layer (accent fill, canvas stroke) beats default pin images — crisper and themed. Selected point = larger + off-white stroke (the style's `feat-point-selected`).
- **Clusters:** enable `cluster: true` on the GeoJSON source at city zoom; show the count in the cluster, expand on click. Keeps hundreds of geotags legible.
- **Choropleth:** polygons colored by a `value` property on a ramp from `--twp-surface-1` → `--twp-accent` (in the style); add a small legend; never rely on color alone — add a label or tooltip.
- **Routes / lines:** accent line, 2px; animate the draw for a showcase (dash-offset over time).
- **Geotag picker:** click-to-drop a marker, show lat/lng in a signature field, snap/confirm; on mobile, a bottom sheet for the confirm (ux-overlays). Store as GeoJSON; for PostGIS, `ST_AsGeoJSON` out and `ST_GeomFromGeoJSON` in.
- **Popup/tooltip:** signature card (surface-1, 1px/8% border, radius 12), not the default white bubble.

## Accessibility & performance
- Map controls (zoom, layers) are real buttons with labels and ≥44px targets; keyboard-pannable; respect `prefers-reduced-motion` for fly-to.
- Never encode data by color alone — pair with size, label, or pattern (color-blind safe).
- Large GeoJSON: simplify geometry server-side, cluster points, or serve vector tiles; don't push megabytes of coordinates to the client.

## In a showcase
Record a map beat for the demo reel (`ux-showcase`): points dropping in, a route drawing, or a
choropleth filling — on the signature basemap, accent on the data. Capture at the target aspect
and cut it into the demo section.

## Checklist
- [ ] MapLibre GL (default) or Leaflet (simple); never Mapbox GL v2+ ; key-free tiles (OpenFreeMap/Protomaps)
- [ ] Signature basemap: light canvas (or dark variant), muted basemap, one accent on the data, quiet labels
- [ ] Points/clusters/choropleth/route/picker use the token colors; selected state distinct
- [ ] Controls are labeled ≥44px buttons, keyboard-pannable, reduced-motion respected
- [ ] Data not encoded by color alone; large data simplified/clustered/tiled
- [ ] PostGIS: ST_AsGeoJSON out, ST_GeomFromGeoJSON in
