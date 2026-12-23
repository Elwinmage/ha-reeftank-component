# ReefTank 🐟
> Part of the [**ReefTech Project Ecosystem**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/en/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech is the aquarium side of [**ElwinTech**](https://elwinmage.github.io/elwintech/en/) — the whole house in Home Assistant, with its animated 3D view.
<p align="center">
  <img src="icon.png"  width="50%"/>
</p>

[![Marketplace Badge](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg?style=flat-square)](https://github.com/hacs/default)
[![IoT Class](https://img.shields.io/badge/IoT%20Class-Calculated-green?style=flat-square)](https://developers.home-assistant.io/docs/architecture_index/#branding)
[![GH-release](https://img.shields.io/github/v/release/Elwinmage/ha-reeftank-component.svg?style=flat-square)](https://github.com/Elwinmage/ha-reeftank-component/releases)
![Installations](https://img.shields.io/badge/dynamic/json?label=Active%20Installs&query=estimated&cacheSeconds=3600&url=https%3A%2F%2Fraw.githubusercontent.com%2FElwinmage%2Fha-reeftank-component%2Fmain%2Fbadges%2Fstats.json&color=CE1126&logo=home-assistant)
[![Ruff Status](https://github.com/Elwinmage/ha-reeftank-component/actions/workflows/main.yml/badge.svg)](https://github.com/Elwinmage/ha-reeftank-component/actions/workflows/main.yml)
[![HA & HACS Validation](https://github.com/Elwinmage/ha-reeftank-component/actions/workflows/hass_and_hacs.yml/badge.svg)](https://github.com/Elwinmage/ha-reeftank-component/actions/workflows/hass_and_hacs.yml)
[![Coverage](https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/badges/coverage.svg)](https://app.codecov.io/gh/Elwinmage/ha-reeftank-component)
[![GH-last-commit](https://img.shields.io/github/last-commit/Elwinmage/ha-reeftank-component.svg?style=flat-square)](https://github.com/Elwinmage/ha-reeftank-component/commits/main)
[![GitHub Clones](https://img.shields.io/badge/dynamic/json?color=success&label=Clone&query=count&url=https://gist.githubusercontent.com/Elwinmage/5432d90f7ee0c30506438c42030dd887/raw/clone.json&logo=github)](https://github.com/MShawon/github-clone-count-badge)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![GH-code-size](https://img.shields.io/github/languages/code-size/Elwinmage/ha-reeftank-component.svg?color=red&style=flat-square)](https://github.com/Elwinmage/ha-reeftank-component)
[![BuyMeCoffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://paypal.me/Elwinmage)

# Supported Languages: <img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pt/README.pt.md)

Home Assistant integration behind the **aquarium card** of [ha-reef-card](https://github.com/Elwinmage/ha-reef-card): a living picture of your tank, lit by your real lamps, populated with animated fish and corals, and carrying your devices and entities.

It stores the aquariums, their pictures and their livestock, records the feedings, and keeps the species catalog up to date. Nothing vendor-specific: it works with Red Sea, Aqua Medic or any other equipment Home Assistant knows.

<p align="center">
  <img src="doc/img/preview.webp" width="80%" alt="The aquarium card"/>
</p>

The aquarium card in action:

[![Watch the video](https://img.youtube.com/vi/ZtYobmQZf9k/0.jpg)](https://www.youtube.com/watch?v=ZtYobmQZf9k)

<!-- ecosystem:start -->

## Related projects

The ReefTech projects fit together: the integrations bring your equipment into Home Assistant, the card displays and drives it, and the backup keeps it running through an outage. Each one also works on its own.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Project</th>
    <th>What it does</th>
    <th>Works with</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Red Sea ReefBeat devices, controlled locally with no cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun and ReefWave.<br />alert blueprint for abnormal modes, calibrations and low battery. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Aqua Medic pumps through the Gizwits cloud API: EcoDrift and SmartDrift wavemakers, DC Runner return and skimmer pumps, Reefdoser EVO 1, EVO 3 and EVO 5 dosing pumps.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>VSON automatic fish feeders through the VSON cloud API: the WP8621 feeder (feed now, battery, low-food alert), plus generic detection of any other VSON device. The WP8621 can also run fully local on ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Cleaning and wear tracking for the equipment Home Assistant cannot talk to: flow pumps, return pumps, skimmers, media reactors, anything you service by hand.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interactive graphical view of each device on your dashboard, and the only way to edit advanced schedules. Reads the three integrations above through the shared <code>reef_role</code> contract, with no card-side configuration. Also draws the power flows of reefbeatEnergyBackup. Its aquarium card brings your tank to life with ha-reeftank-component.</td>
    <td>all four integrations, and ha-reeftank-component for the aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><b>ha-reeftank-component</b><br /><i>(this repository)</i></td>
    <td>A living picture of your tank on the dashboard: your photo, lit by your real lamps, with animated fish and corals, and your devices and entities on it. Stores the aquariums and their livestock, records the feedings.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Fish, corals and textures of the aquarium card, downloaded and kept up to date by ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In development.</b> A 3D-printed chamber and an ESP32-S3 camera that read colorimetric water tests (nitrate, nitrite, iodine...) in place of the eye, on its own or from Home Assistant. Values recorded in ha-reeftank-component, with their trend and the dose a ReefDose, Reefdoser EVO or Chihiros pump in assisted dosing proposes from them, applied after your yes.</td>
    <td>ha-reeftank-component, and ha-reefbeat-component or ha-aquamedic-component for assisted dosing (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><a href="https://github.com/Elwinmage/reef-co2-scrubber"><b>reef-co2-scrubber</b></a></td>
    <td>🚧 <b>In development.</b> A 3D-printed recirculating CO₂ scrubber (soda lime): the air of the skimmer cup goes back through the soda lime instead of being released in the room. With its water trap and its monitoring in Home Assistant: soda lime usage seen by a camera, air flow and trap level, its own Lovelace card and a blueprint for the three alerts.</td>
    <td>on its own: its Lovelace card and its blueprint come with it</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Automation blueprints shared by the whole ecosystem: overdue maintenance found through the <code>reef_role</code> contract, devices that went unreachable, a periodic heater test and a relay watch. Eight languages.</td>
    <td>all four integrations</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Battery backup for power outages. A 24V LiFePO₄ pack driven by a Raspberry Pi, with pump speed degraded progressively according to the state of charge.</td>
    <td>standalone, or alongside ha-reefbeat-component and ha-reef-card</td>
  </tr>
</table>

All of them are documented together on the [ReefTech project page](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Features

- **Your photo, alive**: outline the water on a picture of your tank, the card animates it
- **Real light**: the water takes the colour and the intensity of your lamps (ReefLED or any `light`), dimmed at night but still readable
- **Fish and corals** from the [ReefTank catalog](https://github.com/Elwinmage/reeftank-catalog): shoals, open-water swimmers, sand dwellers, gobies peeking out of their burrow, corals swaying with the pumps
- **Depth**: fish swim behind the rocks you outlined, and rest on the sand at night
- **Drawn tank**: no nice picture of the water? Draw it (water, sand, rock textures) and keep the rest of the photo
- **Devices and entities** dropped on the picture as thumbnails, or outlined on it, clickable; zones that open another picture (the sump in the cabinet)
- **Feeding**: feeders, Red Sea shortcuts or a service record each feeding; the fish rush to the feeding point
- **Inventory**: fish and coral counts as sensors, with their history
- **Marine, freshwater or brackish**: choose the water of the tank, the editor only offers the species living in it
- **Water tests**: KH, Ca, Mg, NO3, PO4… entered from the card, by a service or by [reef-colorimeter](https://github.com/Elwinmage/reef-colorimeter), which reads the vial in place of the eye, kept per parameter as sensors with their history
- **In your house**: with [House View](https://github.com/Elwinmage/ha-house-view-component), the aquarium shows live on its tank in the 3D view of your home

## Installation

### Direct installation

Click here to open the repository directly in the Marketplace and click "Install": [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Elwinmage&repository=ha-reeftank-component&category=integration)

### Search in the Marketplace

Or search for "ReefTank" in *Settings > Marketplace*. On a Home Assistant older than 2026.11, the same steps work in HACS.

Then add the integration (one entry, nothing to configure; with HACS on an older Home Assistant, restart first): [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=reeftank)

The aquarium card itself comes with [ha-reef-card](https://github.com/Elwinmage/ha-reef-card), to install as well.

## Getting started

1. Add a **Reef Aquarium Card** to a dashboard (`custom:reef-aquarium-card`).
2. In its editor, create an aquarium (**New aquarium**), then **Edit the scene**.
3. **Views**: upload a photo of your tank, outline the water, trace the sand line and the rocks.
4. **Devices** and **Light & flow**: drop your devices and entities on the picture, place your lamps.
5. **Livestock**: add your fish and corals, then save.

From the photo to the living tank, each in about two minutes: outlining the water and the rocks, adding livestock and devices, following the lamps, then the tank in House View. A freshwater tank:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-freshwater.webp" width="800" alt="A freshwater tank set up from a photo"/>

… and a 2000 L reef:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-reef.webp" width="800" alt="A 2000 L reef tank set up from a photo"/>

The card configuration only holds the aquarium id; everything else is stored by the integration:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2        # set by the card editor
view: front           # optional
render: static        # optional: static, light or full
```

## The scene editor

A full-screen dialog, opened from the card editor, with seven tabs:

| Tab | What you do there |
|---|---|
| **Aquarium** | Name, water (marine, freshwater or brackish), dimensions, the matching cloud aquarium, light the photos were taken under, render level, water darkness at night |
| **Views** | Pictures; for each water: outline, sand line (front and back), rocks with their depth, clickable zones, drawn background and its textures |
| **Devices** | Your devices and entities by floor and area, dragged onto the picture |
| **Light & flow** | Lamps lighting each water and their position; pumps that make the water move |
| **Livestock** | Fish (species, count, size, home) and corals (species, size, colours, position) |
| **Feeding** | Entities that record a feeding, and where the food falls |
| **Monitoring** | The pH, ORP, room CO2 and KH tests entities, what tells a calibration, the alarm thresholds, and the status of the monitoring |

## Render levels

Each aquarium renders at one of three levels; a card can lower it, e.g. on a slow wall tablet:

| Level | Shows |
|---|---|
| **Static** (`static`) | picture, devices and entities |
| **Light** (`light`) | plus the colour of the lamps |
| **Full** (`full`) | plus fish and corals |

A picture of the technical room with live devices on it is a perfectly good `static` aquarium.

## Water monitoring

ReefTank compares your tank with its own recent history, rather than with universal limits, and raises alarms when it leaves what is usual. pH and ORP can come from any numeric entity; a CO2 sensor in the room is optional. pH does not measure KH: these alarms tell you when to test.

| Alarm | Fires when |
|---|---|
| **pH below its usual level** | The 24 h mean is 0.1 below the median of the last 14 days. With a CO2 sensor, `cause` tells whether the CO2 of the room explains it |
| **pH swing wider than usual** | The 24 h amplitude exceeds the usual one by 50 % |
| **pH day pattern disturbed** | The last 4 hours stay away from the usual shape of the day |
| **ORP below its usual level** | ORP, the pH effect taken out, stays 30 mV below its median for 12 hours |
| **Suspect probe** | A value frozen for 12 hours, no value for 2 hours, repeated spikes, a jump, or pH and ORP no longer moving together for 2 days |
| **KH moving too fast** | Two consecutive KH tests differ by more than 0.5 dKH |

The alarms stay unknown for the first 14 days, while the tank is learned; only the suspect probe works from the start. All thresholds can be set.

Choose the entities once. This service also sets the thresholds:

```yaml
action: reeftank.monitoring_configure
data:
  aquarium: Reefer 425
  ph_entity: sensor.tank_ph
  orp_entity: sensor.tank_orp
  co2_entity: sensor.room_co2
  kh_entity: sensor.reefdose_head_2_last_measurement
  ph_calibration_entity: sensor.tank_ph_last_adjustment
  orp_calibration_entity: sensor.tank_orp_last_adjustment
```

With a KH tests entity (the last measurement of a ReefDose head, for instance), a recent test tells a real KH drop from a CO2 effect or a probe problem (`cause`) and, with the CO2, gives an estimated KH between two tests.

With a calibration entity (the last adjustment date of the probe), a calibration needs no action: the readings around it are dropped and the history follows the new level after 24 hours. For a cleaning or a water change, turn the pause switch on: it turns off by itself after 6 hours.

## Entities

Each aquarium is a device with:

| Entity | State |
|---|---|
| `sensor.<aquarium>_fish` | Number of fish, per species in the attributes |
| `sensor.<aquarium>_corals` | Number of corals, per species in the attributes |
| `event.<aquarium>_feeding` | Last feeding, with its kind (feeder, shortcut, manual) and source |
| `sensor.<aquarium>_feedings_today` | Feedings since midnight |
| `sensor.<aquarium>_water_monitoring` | Status of the monitoring, learning progress in the attributes |
| `sensor.<aquarium>_ph_24_h_mean`, `sensor.<aquarium>_ph_swing_24_h` | 24 h mean and amplitude of the pH |
| `sensor.<aquarium>_orp_without_the_ph_effect` | ORP without the daily effect of the pH |
| `sensor.<aquarium>_kh_estimated` | KH estimated between two tests (needs a test and the CO2) |
| `binary_sensor.<aquarium>_*` | The six alarms above |
| `switch.<aquarium>_pause_monitoring` | Suspends the analysis |
| `sensor.<aquarium>_water_volume` | Net water volume (L), read by the ReefDose dose regulation of the redsea integration |
| `sensor.<aquarium>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_no2`, `_no3`, `_po4`, `_nh3`, `_nh4`, `_o2`, `_salinity` | Last water test of the parameter (KH, Ca, Mg, K, Sr, I, Fe, NO2, NO3, PO4, NH3, NH4, O2, salinity), its date and recent results in the attributes; read by the ReefDose dose regulation of the redsea integration |

And the *ReefTank catalog* device:

| Entity | State |
|---|---|
| `update.reeftank_catalog` | Installed and latest catalog release |
| `button.reeftank_catalog_check_for_updates` | Checks for a new release right away |

## Chihiros dosing pumps

The Chihiros dosing pumps of either [chihiros](https://github.com/TheMicDiet/chihiros-led-control) integration (TheMicDiet's) or [SH1FT-W's](https://github.com/SH1FT-W/chihiros) (Bluetooth) are driven without changing it. ReefTank adds to the pump's device what ha-reef-card and the ReefTech dosers need:

- `doser_heads`: the pump's entities, head by head, under the same keys whatever the integration (the card cannot tell the heads apart without it)
- per head, its **supplement** (`doser_supplement`), chosen in the supplements catalog; choosing one sets the container size of the integration to the largest bottle it is sold in, and, while the assisted dosing of the head is off, the parameter it raises (with its potency when the label gives it)
- per head, its **program** (`doser_schedule`) in the shape of a ReefDose schedule (single, 24 hours, timer, custom, the days), sent with the `doser_schedule` service: through the schedule editor of TheMicDiet's integration, or SH1FT-W's `set_dosing_program`.
  A pump cannot be asked for its program: one set in the Chihiros app is not known. ReefTank then says `external` instead of showing the draft of the editor, and works out from the pump's counter, after a whole day, what that program looks like (`observed` attribute: volume, times to about 5 minutes, only the days a dose was seen on). An estimate: a manual dose made from the app counts in it. Saving a program from Home Assistant replaces the one of the app
- per head, its **daily dose** (`doser_daily_dose`): the one of its program, or the estimated one (unknown until then)
- per head, the **assisted dosing** of the ReefDose: the tests of the aquarium the pump is placed on (or of the only aquarium), the volumes the pump reports dosed; a dose is applied to the program of the head, and offered to `water_test` / `dose_advice` / `dose_apply`. Its entities are hidden while it is off, all but the mode
- per head, two maintenance tasks: calibration (every 4 weeks, done by itself when the pump reports a calibration) and tube replacement (every 6 months)
- the **water tests**, **parameters** and **supplements** of the [ReefTech catalog](https://github.com/Elwinmage/reeftech-catalog), downloaded and kept up to date as soon as a pump is driven (*ReefTank dosing catalog* device: an update entity per section, automatic updates, *Update now*); the snapshot shipped with ReefTank serves before the first download and offline

## Services

| Service | Effect |
|---|---|
| `reeftank.feed` | Records a feeding (feeders unknown to Home Assistant, scripts) |
| `reeftank.livestock_add` | Adds animals to the inventory |
| `reeftank.livestock_remove` | Removes animals (losses, rehoming) |
| `reeftank.monitoring_configure` | Chooses the monitored entities and the thresholds |
| `reeftank.monitoring_reset` | Forgets the history to learn again (new probe) |
| `reeftank.water_test` | Records the result of a water test (parameter, value, date if not now) |
| `reeftank.water_test_update` | Corrects the value and/or the date of a recorded result (`at` as the chemistry sensor lists it) |
| `reeftank.water_test_delete` | Removes a recorded result (a test done wrong) |
| `reeftank.dose_advice` | Gives the last test of a chemistry with its trend and the dose each assisted doser proposes; `water_test` answers the same when a response is asked for |
| `reeftank.dose_apply` | Sends a proposed dose to its doser (`advice`: the id returned with the proposal) |
| `reeftank.doser_schedule` | Sends a program to a head of a Chihiros doser (`device_id`, `head`, `schedule` in the ReefDose shape) |

`aquarium` is the aquarium's name, id or device id.

```yaml
action: reeftank.livestock_add
data:
  aquarium: Reefer 425
  species: chromis_viridis
  count: 3
```

```yaml
action: reeftank.water_test
data:
  aquarium: Reefer 425
  parameter: kh
  value: 8.2
```

## Species catalog

Fish, corals and textures come from the [ReefTank catalog](https://github.com/Elwinmage/reeftank-catalog), downloaded on the first start (github.com must be reachable once), then kept up to date:

- a new release is installed automatically; *Settings → Devices & services → ReefTank → Configure* turns this off;
- `button.reeftank_catalog_check_for_updates` checks right away instead of waiting for the next check (every 12 hours);
- only what changed is downloaded, and an interrupted update leaves the previous catalog in place.

Your own species go in `<config>/reeftank/catalog/` (same layout as the catalog): they appear in the editor without restarting.

## In House View

[House View](https://github.com/Elwinmage/ha-house-view-component) draws your home in 3D on the dashboard: your plan on its terrain, lights, weather, seasons. With ReefTank installed, your aquariums take their place in it:

- **A zone at the size of the tank**: in the editor of House View, *Clickable zones* → *Add an aquarium* puts a rectangle on a wall (the front of the tank) or on a floor (its top), sized from the dimensions of the **Aquarium** tab
- **Live on its tank**: the zone shows the aquarium card, fish moving, in the view you choose (its default view otherwise)
- **A tap** on the zone opens the aquarium view in a window, with its devices and entities
- **Alarms**: the water monitoring alarms raise the alarm badge of House View, with nothing to set

Nothing to configure on the ReefTank side: House View finds the aquariums by itself. The aquarium card of [ha-reef-card](https://github.com/Elwinmage/ha-reef-card) must be installed.

House View in action:

[![Watch the video](https://img.youtube.com/vi/MyXz5AVbtJI/0.jpg)](https://www.youtube.com/watch?v=MyXz5AVbtJI)

## Technical reference

Data model, WebSocket API, rendering pipeline, fish behaviour, sprite format and catalog updates: [technical reference](doc/en/technical.md) (in English).

## Development

The test suite covers the integration fully and CI keeps it that way. `scripts/gen_readme.py` regenerates this page and its seven translations: edit it, not the generated files.

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python3 scripts/check_translation.py
python3 scripts/gen_readme.py
```
