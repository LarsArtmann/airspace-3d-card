# Airspace 3D Card

A Home Assistant dashboard card that shows live aircraft over a 3D vector model of the terrain around your home.

![Demo: orbit view, then a selected aircraft with its data card](https://raw.githubusercontent.com/LarsArtmann/airspace-3d-card/main/docs/demo.gif)

![Orbit view with a selected aircraft](https://raw.githubusercontent.com/LarsArtmann/airspace-3d-card/main/docs/orbit.jpg)

<p>
  <img src="https://raw.githubusercontent.com/LarsArtmann/airspace-3d-card/main/docs/top.jpg" alt="Top view" height="360">
  <img src="https://raw.githubusercontent.com/LarsArtmann/airspace-3d-card/main/docs/phone.jpg" alt="Phone layout" height="360">
</p>

_Pictures: demo traffic over Grenoble, France. The card draws the same view for your own location. Demo aircraft show a drawn placeholder picture; real traffic shows the aircraft photo from the data source._

The card reads your home location from Home Assistant, downloads open elevation data for that area, and draws it as glowing contour lines or a wireframe grid. Aircraft from the Flightradar24 integration fly over it at true altitude.

## Features

- Terrain for any location on Earth. Nothing about the location is stored in this repository or in the card file.
- Contour view (sectional-chart style, with index contours and coastline) or grid view.
- Each aircraft has a drop line to the ground, a one-minute leader, and an ATC-style tag (callsign, altitude in hundreds of feet, climb arrow, ground speed).
- Ticker with the nearest aircraft: distance, direction, altitude and elevation angle from home. Tap one to select it.
- Selected aircraft: azimuth and elevation from home, slant range, height above home, terrain height below, track at altitude.
- Three views: Orbit, From home (look around from above your house), Top.
- ATC view: a flat, radar-style plan view in Top mode, with data blocks, airports, runways and navaids. See [ATC view](#atc-view).
- Automatic vertical scale. Low hills and high mountains look equally steep, so a site with 300 m of relief shows as much shape as the Alps.
- A **?** button opens a key that points at every control and explains it, with a legend for the ATC view. Numbers follow the number format in your Home Assistant profile.
- Range rings in miles, kilometres or nautical miles.
- Watched flights: pick out chosen aircraft by flight number, callsign or tail number. They get their own colour, are always labelled, and come first in the ticker. Add them from the card itself or from the config.
- Two terrain sizes with an Area switch. Each device remembers its own choice, so a phone can stay small while a PC shows more land.
- three.js is bundled. No CDN is needed at run time.

## Requirements

- Home Assistant with a home location set.
- The [Flightradar24 integration](https://github.com/AlexandrErohin/home-assistant-flightradar24). The card reads the `flights` attribute of `sensor.flightradar24_current_in_area`.
- A browser with WebGL.
- Internet access the first time the card loads a location (see Terrain data).

If the sensor is not found, the card shows labelled demo traffic so you can check the terrain.

## Installation

### Home Assistant 2026.11 and later (Marketplace)

1. Settings → **Marketplace** → **Add from link**.
2. Paste `https://github.com/LarsArtmann/airspace-3d-card`. If Home Assistant asks for the type, select **Dashboard**. Custom repositories need a connected GitHub account.
3. Install **Airspace 3D Card** and reload the browser. The Marketplace adds the dashboard resource.

### Home Assistant 2026.10 and earlier (HACS)

1. HACS → menu → **Custom repositories**.
2. Add `https://github.com/LarsArtmann/airspace-3d-card`. Type: **Dashboard**.
3. Install **Airspace 3D Card** and reload the browser.

_This fork tracks upstream [Eastyuk/airspace-3d-card](https://github.com/Eastyuk/airspace-3d-card) and ships its robustness fixes (terrain download timeout, texture disposal) ahead of an upstream release._

### Manual

1. Copy `dist/airspace-3d-card.js` to `config/www/`.
2. Settings → Dashboards → Resources → add `/local/airspace-3d-card.js` as a **JavaScript module**.

### Add the card

1. Add a view to a dashboard and set its type to **Panel (single card)**.
2. Add a card, select **Manual**, and enter `type: custom:airspace-3d-card`.

### Location

The card sets its location by itself. It uses the home location of your Home Assistant (Settings → System → General), so most users do not configure anything.

- If the home location is not set, the card shows "Home location is not set in Home Assistant" in its status line and draws nothing. Set the location in Home Assistant, or add `latitude` and `longitude` to the card.
- To show a different place, set `latitude` and `longitude` in the card configuration. These override the home location.

## Configuration

Minimal:

```yaml
type: custom:airspace-3d-card
```

The card works best as the only card in a **Panel** view.

| Option                           | Default                                | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| -------------------------------- | -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `entity`                         | `sensor.flightradar24_current_in_area` | Sensor with a `flights` attribute.                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `title`                          | `Airspace`                             | Heading text.                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `latitude`, `longitude`          | Home Assistant home                    | Centre of the model.                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `radius_km`                      | `24`                                   | Half-width of the terrain square (5 to 80). This is the small size of the Area switch.                                                                                                                                                                                                                                                                                                                                                                                                    |
| `radius_wide_km`                 | `40`                                   | Half-width of the large size of the Area switch (5 to 80). The switch shows only when this is larger than `radius_km`. Set `0` to hide the switch.                                                                                                                                                                                                                                                                                                                                        |
| `grid_m`                         | `200`                                  | Terrain grid spacing in metres (50 to 1000).                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `rings`                          | `[3, 5, 10]`                           | Range ring radii.                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `ring_unit`                      | `mi`                                   | `mi`, `km` or `nm`. Also used for distances in the ticker and data card.                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `places`                         | none                                   | List of `{name, lat, lon}` labels for orientation.                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `ticker`                         | `5`                                    | Number of nearest aircraft in the ticker, capped at 20. `0` or `false` hides it. Watched flights always show too — up to three more than the ticker size.                                                                                                                                                                                                                                                                                                                                 |
| `view`                           | `orbit`                                | Start view: `orbit`, `top` or `house`.                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `terrain_style`                  | `contour`                              | `contour` or `grid`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `exaggeration`                   | auto                                   | Vertical scale of the Auto button, 1 to 20. Auto makes relief × scale about 6 % of the area width, rounded to 0.5, from ×1 to ×10. Example: ×1.5 in the Alps, ×6 in low hills, ×10 on flat land. The bar shows three buttons: ×1, the auto value (for example ×6) and twice the auto value. Aircraft get the stretch only up to a band a little above the highest land; above it they rise at true scale, so airliners at cruise stay in view. The data card always shows true altitudes. |
| `contour_interval_ft`            | auto                                   | Contour interval. Auto picks 10 to 2000 ft from the relief in view (highest minus lowest land), for about 28 lines at most.                                                                                                                                                                                                                                                                                                                                                               |
| `contour_index_every`            | auto                                   | Every n-th contour is a bright index contour. Auto puts the bright lines on round heights (4 or 5). With your own `contour_interval_ft` the default is 4.                                                                                                                                                                                                                                                                                                                                 |
| `eye_height_ft`                  | `400`                                  | Eye height above home in the From home view.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `auto_rotate`                    | `true`                                 | Slow rotation in Orbit view until you touch it.                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `height`                         | `70vh`                                 | CSS height. Panel and sections views set this automatically.                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `home_label`                     | `Home`                                 | Label on the home marker.                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `terrain_url`                    | AWS Terrain Tiles                      | Terrarium-encoded tile URL template with `{z}/{x}/{y}`.                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `terrain_zoom`                   | auto                                   | Tile zoom level.                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `highlight`                      | none                                   | List of flight numbers, callsigns or registrations to watch, for example `[BA285, N123AB]`. Case, spaces and dashes do not matter.                                                                                                                                                                                                                                                                                                                                                        |
| `highlight_color`                | `#ff5fd2`                              | Colour for watched aircraft. A hex colour or a colour name.                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `highlight_entity`               | auto                                   | Sensor with a `flights` attribute that lists watched flights. Auto uses the Flightradar24 integration's "Additional tracked" sensor when it exists. Set `false` to turn it off.                                                                                                                                                                                                                                                                                                           |
| `track_entity`, `untrack_entity` | auto                                   | Text entities that add a flight to, and remove a flight from, the integration's watch list. Auto uses the Flightradar24 integration's "Add to track" and "Remove from track". Set `false` to hide the entry box.                                                                                                                                                                                                                                                                          |
| `airports`                       | `true`                                 | Airports and navaids in the ATC view. `false` turns them off and stops the data request.                                                                                                                                                                                                                                                                                                                                                                                                  |
| `airports_url`                   | jsDelivr, `data` branch                | URL template with `{tile}` (for example `37_-122`) for your own copy of the airport tiles.                                                                                                                                                                                                                                                                                                                                                                                                |
| `demo`                           | `false`                                | Show demo traffic and ignore the sensor. Demo aircraft use drawn placeholder pictures.                                                                                                                                                                                                                                                                                                                                                                                                    |

Example with labels:

```yaml
type: custom:airspace-3d-card
title: My Airspace
ring_unit: km
rings: [5, 10, 20]
places:
  - { name: Airport, lat: 47.2602, lon: 11.3439 }
  - { name: Summit, lat: 47.3122, lon: 11.3826 }
```

## ATC view

Press **Top**, then **ATC**. The card changes to a flat plan view, like a radar scope or a sectional chart. Press **ATC** again, or any other view, to go back. Your vertical scale comes back when you leave.

![ATC view](https://raw.githubusercontent.com/LarsArtmann/airspace-3d-card/main/docs/atc.jpg)

**Aircraft**

| Symbol      | Meaning                                                                                                                                   |
| ----------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Triangle    | Aircraft, pointing along its track. Amber for normal traffic, the watch colour for watched flights, white when selected.                  |
| Dots behind | The last positions reported.                                                                                                              |
| Line ahead  | One minute of travel at the current ground speed.                                                                                         |
| Data block  | Line 1: callsign. Line 2: altitude in feet and ground speed in knots. Line 3: route, from > to (IATA codes), when the data source has it. |

Aircraft on the ground show as small dim dots with no data block, unless watched or selected. Data blocks that fall under the heading fade out. Tap a triangle or a data block to open the data card. Tags, Show All / Watched and the watch list work the same as in 3D.

**Map**

| Symbol                | Meaning                                                                                         |
| --------------------- | ----------------------------------------------------------------------------------------------- |
| Blue airport          | Airport with a control tower. `CT 124.0` is the tower frequency.                                |
| Magenta airport       | Airport without a tower. The number is the CTAF or UNICOM frequency.                            |
| Runway lines          | Runways to scale. A circle marks airports with runways up to 8,069 ft, as on a sectional chart. |
| Small dot or ring     | Airport without runway data. A filled dot has a hard surface.                                   |
| Name instead of ident | A private strip with no ICAO or FAA code. Its short name shows when you zoom in.                |
| Blue hexagon          | VOR, VOR-DME or VORTAC, with ident and frequency.                                               |
| Dotted circle         | NDB.                                                                                            |
| Blue line             | Coastline. Faint lines are the bright terrain contours.                                         |
| Rings, ticks, N/E/S/W | Your range rings, a tick every 10°, and the compass points. North is up.                        |

Small airports, frequencies and navaid frequencies show as you zoom in, so the map stays readable.

**Airport data.** From [OurAirports](https://ourairports.com/data/) (public domain): 49,000 airports and seaplane bases (no heliports or closed airports) and 11,000 navaids, worldwide. The data is packed into 1° tiles on this repository's [`data` branch](https://github.com/Eastyuk/airspace-3d-card/tree/data). The card downloads the 2 to 4 tiles around your home through jsDelivr the first time you open the ATC view. To turn it off, set `airports: false`.

**Not for navigation.** The data is a snapshot and can be out of date. Airspace boundaries (Class B, C, D) are not shown. Data blocks can overlap in busy airspace.

## Watched flights

Use this to spot one aircraft among the rest, for example when someone you know is flying in.

**From the data card.** Select an aircraft and press **Watch** next to Close. The card sends its flight number (or registration if there is none). Press **Unwatch** to remove it.

**From the panel.** Press **Traffic** in the bottom bar. The panel has the tags switch, the Show switch, an entry box and the watch list. Type a flight number (`BA285`), a callsign or a tail number (`G-XLEE`) and press Add. The card sends it to the Flightradar24 integration's watch list, so every device shows it. Press × to stop watching.

**From the config.** `highlight: [BA285, N123AB]` marks those aircraft whenever they are in your area. These entries show as "config" in the panel and are changed in the config only.

What a watched aircraft gets:

- Its own colour for the marker, lines and tag, and a thin trail at altitude.
- A halo that pulses around the marker, so it is easy to find in busy airspace. The halo is static when the device asks for reduced motion.
- A tag even when Tags is off.
- First place in the ticker, with flight number and callsign.

**Show: All / Watched.** The same panel has a Show switch. "Watched" hides all other aircraft, tags and ticker entries. An aircraft that you select stays visible. With nothing watched, the switch has no effect. To keep the other aircraft as plain markers and label only the watched ones, leave Show on All and set Tags to Off.

Things to know:

- The integration follows a watched flight anywhere in the world, not only inside your area. A far flight shows in the ticker with its distance and bearing, and its data card shows the ETA. It is drawn over the terrain when it comes into view.
- Flight number and callsign often differ (`BA285` flies as `BAW5L`). The card matches on flight number, callsign and registration.
- If Flightradar24 does not find what you typed, nothing is added and there is no error. Check the spelling, or wait until the flight is airborne.
- The entry box changes the integration's watch list in Home Assistant. It is shared by all users and devices.
- Without the Flightradar24 integration's watch list entities, the entry box is hidden and only `highlight` works.

## Terrain area

The Area buttons in the bottom bar switch between `radius_km` and `radius_wide_km`. The labels show the two sizes in your ring unit.

- The choice is kept in the browser, for each device separately. On first use the card picks the large size on screens 800 px wide or more, and the small size on narrower screens.
- The large size draws about 2.7 times as many lines as the small size at the defaults. If a phone feels slow, use the small size.
- Switching rebuilds the terrain in about a second. The first use of a size downloads its tiles (about 2 MB for 40 km).
- The view, vertical scale, terrain style and selected aircraft are kept. The altitude track of the selected aircraft starts again.

## Terrain data

- Source: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, hosted on AWS Open Data), Terrarium format. No key or account.
- The browser downloads the tiles that cover your area (about 4 to 16 tiles, 1 to 2 MB at the defaults), resamples them to the grid, and keeps the result in the browser (IndexedDB). Later loads do not download again.
- If the download fails, the card draws flat terrain and the status line turns red and says "Terrain download failed".

### Privacy

The tile request tells the tile server which map tiles your browser needs. One tile is about 30 to 40 km wide at the default settings, so the server sees your region, not your address. Your coordinates are not sent anywhere else. To avoid the request, set `terrain_url` to your own tile server. The ATC view also fetches airport tiles from jsDelivr (cdn.jsdelivr.net). One airport tile is 1° wide (about 110 km), so it shows your region in the same way. Set `airports: false` to stop it.

### Attribution

Terrain data comes from several open sources, which depend on the region. See the [Terrain Tiles attribution list](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). For the United States: 3DEP (formerly NED), GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. The card shows a credit link when it uses the default source.

## Limits

- Aircraft data is only as fresh as the sensor. The Flightradar24 integration updates about every 20 s. The card moves each aircraft along its track between updates and stops after 90 s without a new fix.
- Altitudes are barometric, as reported. Height above home is baro altitude minus terrain height at home, so it has the usual pressure error.
- Altitude history starts when the card opens. Older track shows as a ground track only.
- Aircraft without ADS-B, or filtered by the data provider, do not appear.

## Troubleshooting

| What you see                                                                  | Cause                                                          | Action                                                                                                                                                     |
| ----------------------------------------------------------------------------- | -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| "Home location is not set in Home Assistant"                                  | Home Assistant has no home location (or it is 0, 0).           | Set it in Settings → System → General, or add `latitude` and `longitude` to the card.                                                                      |
| "... not found · demo traffic"                                                | The sensor in `entity` does not exist.                         | Install the Flightradar24 integration, or set `entity` to your sensor.                                                                                     |
| "Terrain download failed ... flat terrain" (red dot)                          | The browser could not download the terrain tiles.              | Check internet access and content blockers, then reload.                                                                                                   |
| The terrain looks flat, but the status is normal and "home ... ft" is correct | Display scale. One hill is small in a 50 to 80 km view.        | Press the third scale button, press the smaller Area button, or set a smaller `contour_interval_ft`. For a close-up use `radius_km: 10` and `grid_m: 100`. |
| "Custom element doesn't exist: airspace-3d-card"                              | The browser has not loaded the card file.                      | Reload the browser. In the phone app: Settings → Companion app → Debugging → Reset frontend cache.                                                         |
| The terrain is in the wrong place                                             | `latitude` and `longitude` are swapped or have the wrong sign. | West longitudes and south latitudes are negative.                                                                                                          |

## Development

```
npm install
npm run build
```

Source is in `src/`. The build writes `dist/airspace-3d-card.js`.

## Licence

MIT, copyright Brian Eastwood. The bundle includes [three.js](https://threejs.org/) (MIT); its licence notice is at the end of the bundle.
