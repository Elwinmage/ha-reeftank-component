# ReefTank — technical reference

> Design and internals of the `reeftank` integration and of the aquarium
> card of ha-reef-card. For installing and using it, see the
> [README](../../README.md).

- [1. Overview](#1-overview)
- [2. Components and responsibilities](#2-components-and-responsibilities)
- [3. Data model](#3-data-model)
- [4. Storage](#4-storage)
- [5. Backend API](#5-backend-api)
- [6. Entities](#6-entities)
- [7. Feeding pipeline](#7-feeding-pipeline)
- [8. Rendering pipeline](#8-rendering-pipeline)
- [9. Light](#9-light)
- [10. Sprites and asset pipeline](#10-sprites-and-asset-pipeline)
- [11. Fish behaviour](#11-fish-behaviour)
- [12. Corals](#12-corals)
- [13. Editor](#13-editor)
- [14. Asset catalog](#14-asset-catalog)
- [15. Performance budget](#15-performance-budget)
- [16. Development](#16-development)
- [17. Open points](#17-open-points)
- [18. Monitoring](#18-monitoring)
- [19. House View](#19-house-view)

## 1. Overview

The user picks (or creates) an aquarium, uploads one or more photos of it,
outlines the water regions (main tank, sump) and the decor, drops devices and
entities on the picture, and declares the livestock. The card then renders:

- the photo, with the water region **tinted by the light the lamps produce
  right now** (same colour model as the ReefLED beam) — or, per region, a
  **drawn tank** (water, sand, rock) in place of the photographed water,
  the rest of the picture kept;
- **animated fish** swimming with species-specific behaviour, hiding behind the
  decor according to depth, crawling on the sand, living around a home or in
  a burrow, going to sleep at night, rushing to the feeding point when food
  is dropped;
- **animated corals**, recolourable, opening by day and closing at night,
  swaying with the flow of the pumps;
- clickable **devices** (open the device view) and **entities** (existing card
  elements);
- clickable **hotspots** opening the view of a device outlined on the picture,
  or switching to other pictures (e.g. cabinet door open
  showing the sump), each with its own elements.

It must work **without** the `redsea` integration (e.g. Aqua Medic only); Red
Sea cloud data, when available, only pre-fills and filters.

### Render levels

The simulation is optional. Every aquarium renders at one of three levels:

| Level | Shows | Needs in the document | Cost |
|---|---|---|---|
| `static` | Background, devices, entities, hotspots | `views[].image` + `elements` / `hotspots` | No canvas, no animation loop |
| `light` | `static` + light tint of the water regions | + `regions` and `waters[].lights` | One CSS layer, updated on state change |
| `full` | `light` + decor occlusion, corals, fish, feeding animation | + `decor`, `livestock`, `corals` | Canvas + animation loop |

- `static` is a complete, first-class mode, not an unfinished `full`: a
  picture of the cabinet, the sump or the technical room with live devices and
  entities on it — also useful for non-aquarium pictures.
- The level is set per aquarium (`render.level`, default `full`) and can be
  **lowered per card** (`render: static` in the card config), e.g. `full` on the
  desktop, `static` on a weak wall tablet. A card can never raise it.
- A view without `regions` is rendered `static` whatever the level.
- `prefers-reduced-motion` lowers `full` to `light`.
- Livestock, feeding events and their entities do not depend on the render
  level: the inventory and the last-feeding date work in `static` too.
- In the editor, the steps that only matter above `static` (decor, lights,
  livestock placement) are optional and can be skipped.

## 2. Components and responsibilities

```mermaid
flowchart LR
  subgraph HA[Home Assistant]
    RT[reeftank integration<br/>scenes, images, catalog,<br/>livestock, feeding]
    RS[redsea integration<br/>optional]
    AM[aquamedic integration<br/>optional]
    REG[(device / entity<br/>registries)]
  end
  subgraph FE[Frontend]
    CARD[ha-reef-card<br/>aquarium view + scene editor]
  end
  CARD -- WS reeftank/* --> RT
  CARD -- WS redsea/aquariums<br/>only if loaded --> RS
  CARD -- hass.devices / hass.entities --> REG
  RT -- listens to feeder entities --> REG
```

| Component | Owns | Does not own |
|---|---|---|
| **`reeftank`** (this repo) | Scenes, uploaded images, asset catalog, livestock, feeding events, water monitoring, entities | Any vendor-specific knowledge |
| **`redsea`** | `redsea/aquariums` WebSocket command: cloud aquariums + linked HA devices | Scene storage |
| **ha-reef-card** | `custom:reef-aquarium-card`: rendering, scene editor, composition of `reeftank` + optional vendor data | Persistence |
| **[reeftank-catalog](https://github.com/Elwinmage/reeftank-catalog)** | Species (fish, corals), textures and presets, published as releases | Code: it only ships data |

**No Python dependency between integrations.** `reeftank` never reads
`hass.data["redsea"]`. The card composes both: it calls `redsea/aquariums`
only when `redsea` is in `hass.config.components`. Other vendors (Aqua Medic…)
may later expose an equivalent command without any change here.

The aquarium card checks that `reeftank` is loaded and shows an
"install the reeftank integration" message otherwise. The other cards of
ha-reef-card (devices, maintenance…) do not depend on it.

## 3. Data model

One **aquarium** document per tank. Key rules:

- **Waters** (main tank, sump…) are separate from **views** (pictures). Two
  views showing the same tank share its livestock and lights.
- **`water_type`** (`marine`, `freshwater` or `brackish`; `marine` for a
  document saved before it existed) is the water of the tank. The card asks
  the catalog only for the species living in it (`reeftank/catalog` with
  `water_type`); a species lists the waters it lives in (`water_types`) and a
  species that does not say is a marine one. A water may hold `plants`, placed
  like corals (`view`, `pos`, `z`, `size_cm`), without a recolour.
- **Livestock is the real inventory** (source of truth); rendering derives
  from it and may be capped.
- All picture coordinates are **normalised to the image** (`0..1`), so a photo
  can be replaced by another resolution without breaking anything.
- Depth `z` is numeric (`0` = front glass, `1` = back wall). The editor's
  *front / middle / back* are presets (`0.2 / 0.5 / 0.8`).
- Every document carries a `version` for migrations.

```json
{
  "version": 1,
  "id": "a1b2",
  "name": "Reefer 425",
  "cloud": { "provider": "redsea", "uid": "00000000-…" },
  "water_type": "marine",
  "preset": "reefer-425-g2",
  "dimensions_cm": { "length": 121.9, "width": 60.9, "height": 40.6 },
  "water_volume_l": 425,
  "photo_light": "white",
  "render": { "level": "full", "max_fish": 30, "caustics": false,
              "night_darkness": 0.55 },

  "waters": {
    "main": {
      "lights": [
        { "device_id": "abc", "x": 0.3 },
        { "device_id": "def", "x": 0.7 }
      ],
      "flow": ["number.reefwave_1_speed"],
      "sand_band": 0.12,
      "livestock": [
        { "id": "l1", "kind": "fish", "species": "chromis_viridis", "count": 7,
          "size_cm": [5, 8], "added": "2026-03-14", "note": "" },
        { "id": "l2", "kind": "fish", "species": "cryptocentrus_cinctus",
          "count": 1, "home": [0.72, 0.9, 0.3] }
      ],
      "corals": [
        { "id": "c1", "species": "euphyllia_glabrescens", "view": "front",
          "pos": [0.42, 0.71], "z": 0.5, "size_cm": 10,
          "palette": ["#5c2d91", "#9be564", "#2a7fff"],
          "added": "2026-05-02" }
      ],
      "plants": [
        { "id": "p1", "species": "anubias_barteri", "view": "front",
          "pos": [0.2, 0.8], "z": 0.4, "size_cm": 20 }
      ]
    },
    "sump": {
      "lights": [{ "entity_id": "light.refugium", "x": 0.5 }]
    }
  },

  "feeding": {
    "sources": [
      { "id": "f1", "type": "entity", "entity_id": "sensor.feeder_last_feed" },
      { "id": "rs", "type": "entity", "entity_id": "switch.reefbeat_feeding" }
    ],
    "dedup_s": 120,
    "duration_s": 45
  },

  "views": {
    "front": {
      "image": "a1b2/front.webp",
      "regions": [
        { "water": "main",
          "quad": [[0.08, 0.10], [0.92, 0.10], [0.92, 0.55], [0.08, 0.55]],
          "sand": [[0.08, 0.50], [0.40, 0.48], [0.92, 0.49]],
          "sand_back": [], "drawn": false }
      ],
      "backdrop": { "mode": "photo", "rock": null, "sand": null },
      "decor": [
        { "id": "d1", "z": 0.2,
          "poly": [[0.10, 0.50], [0.18, 0.40], [0.25, 0.52]] }
      ],
      "elements": [
        { "kind": "device", "device_id": "abc", "pos": [0.30, 0.04] },
        { "kind": "device", "device_id": "feeder1", "pos": [0.62, 0.08],
          "roles": ["feeding_point"], "source": "f1" },
        { "kind": "entity", "type": "common-sensor",
          "entity_id": "sensor.temp", "pos": [0.85, 0.60],
          "hide_label": false, "text_color": "#ffcc00" }
      ],
      "hotspots": [
        { "poly": [[0.1, 0.6], [0.9, 0.6], [0.9, 0.95], [0.1, 0.95]],
          "goto": "cabinet" },
        { "poly": [[0.7, 0.7], [0.8, 0.7], [0.8, 0.9], [0.7, 0.9]],
          "device_id": "<ha device id>" }
      ]
    },
    "cabinet": {
      "image": "a1b2/cabinet.webp",
      "regions": [{ "water": "sump", "quad": [] }],
      "elements": [],
      "hotspots": []
    }
  },
  "default_view": "front"
}
```

Notes:

- `dimensions_cm` uses the Red Sea cloud naming: `length` = X (front, left to
  right), `width` = Y (depth, front glass to back wall), `height` = Z.
- `water_volume_l` is the net water volume in litres (tank and sump, without
  rock and sand), optional. The editor pre-fills it from the cloud
  aquarium's `net_water_volume` (converted from gallons when the cloud
  account counts in gallons).
- `quad` is a 4-corner quadrilateral (photos are rarely shot square-on); the
  editor starts from a rectangle.
- `sand` is where the sand meets the front glass, as seen on the picture: a
  polyline of 2 points or more, left to right, following its bumps; empty,
  the water's `sand_band` (share of the height) is used. Fish keep above it;
  sand dwellers (`sand` profile) crawl on it.
- `sand_back` is where the sand meets the back wall, as seen on the picture
  (same form), for a picture showing the top of the sand: the sand surface
  goes straight from the front line to the back one (a slope, a bank at the
  back). Empty, the sand is as high at the back as at the front.
- `livestock[].home` is where the animals of a line live (a burrow, a host
  anemone), as `[u, v, z]` in the water: `u` along the front glass, `v` from
  the surface down, `z` from the front glass back, each `0..1`. They stay
  within the territory of their species (`behavior.territory_cm`). In water
  space, so the same home works on every view of the water.
- `regions[].drawn`: the water of that region is drawn (water, sand below
  the sand line, decor polygons filled with rock) instead of shown from the
  picture; the rest of the picture (stand, cabinet, wall) stays. The
  textures are the view's `backdrop.rock` and `backdrop.sand` (catalog ids;
  none: the first of the catalog, else a built-in texture). The editor keeps
  the picture, to outline. (`backdrop.mode: "drawn"`, from a first version,
  draws every region of the view.)
- `lights[].x` is the lamp position along the tank, `0..1`. A light is either
  a `device_id` (ReefLED, G1/G2/virtual) or any `light` `entity_id` with colour
  and brightness.
- `flow` lists speed entities (ReefWave, DC Runner…) that modulate coral sway
  and fish drift.
- `livestock[].count` is the real count; `render.max_fish` caps what is drawn.
  A species without sprites stays in the inventory, unrendered.
- Corals belong to a water, but are positioned on a given `view`.
- A `feeding_point` element references a `feeding.sources[].id`; with no
  `source`, it reacts to any feeding of that aquarium.

## 4. Storage

Nothing heavy goes in the Lovelace configuration. The card config is only:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2
view: front         # optional: the view shown first (default: the aquarium's)
render: static      # optional: lowers the aquarium's render level on this card
```

The card is in the dashboard card picker (*ReefTank aquarium*, with a
preview); its editor holds the aquarium choice and the *Edit the scene*
button.

| What | Where | Why |
|---|---|---|
| Aquarium documents | `Store` → `.storage/reeftank` | Versioned, migrated, in HA backups |
| Uploaded photos | `/config/reeftank/images/<aquarium_id>/` | In HA backups; private, served to authenticated requests only |
| Downloaded catalog | `/config/reeftank/pack/` | Species and textures of the catalog releases, replaced by updates |
| User catalog additions | `/config/reeftank/catalog/` | Custom species, merged over the downloaded ones |

Static paths (public species catalog): `/reeftank/catalog/pack/…` and
`/reeftank/catalog/user/…`.

Uploaded photos show the user's home (tank, cabinet, technical room): they
are **not** a static path, which would serve them to anyone holding the URL.
`GET /api/reeftank/images/<aquarium_id>/<file>.webp` is an authenticated view
(`requires_auth`). An `<img>` cannot send the bearer token, so the WebSocket
API hands out URLs signed with `async_sign_path` (`?authSig=…`): bound to the
user's refresh token (revoked on logout) and valid 24 h (`images_ttl`). The
card renews them with `reeftank/images/sign` before they expire, or on a
`401` from an `<img>`. Responses are `Cache-Control: private`.

### Background photo uploads

User photos are normalised server-side before being stored:

| Step | Rule |
|---|---|
| Accepted input | JPEG, PNG, WebP; HEIC/HEIF through `pillow-heif` when installed |
| Max upload size | 20 MB (rejected above) |
| Orientation | EXIF orientation applied, then dropped (phone photos are often stored rotated) |
| Metadata | All EXIF stripped on re-encode — phone photos carry GPS coordinates |
| Resolution | Long edge capped at 2560 px |
| Output | WebP, quality ~85 |

Catalog assets (atlases, textures, preset pictures) are not uploads: they are
produced by the scripts of reeftank-catalog in their final format.

## 5. Backend API

### WebSocket commands

| Command | Payload | Returns |
|---|---|---|
| `reeftank/aquarium/list` | — | `[{id, name, revision, water_type, preset, cloud, render_level, views}]` |
| `reeftank/aquarium/get` | `{aquarium_id}` | `{document, entities, images, images_ttl}` |
| `reeftank/aquarium/subscribe` | `{aquarium_id}` | the same payload now and on every change; `{deleted: true}` |
| `reeftank/aquarium/save` (admin) | `{document, expected_revision?}` | `{document, entities, images, images_ttl}`; error `conflict` when the revision moved, `invalid_format` |
| `reeftank/aquarium/delete` (admin) | `{aquarium_id}` | — (removes device, entities, pictures) |
| `reeftank/images/sign` | `{paths: ["<aquarium_id>/<file>.webp", …]}` (≤ 64) | `{path: signed_url}`; invalid paths left out |
| `reeftank/catalog` | `{water_type?}` | merged catalog (downloaded + user), asset names turned into URLs; `pack: {version, updating}`. With `water_type` (`marine`, `freshwater`, `brackish`), only the species living in that water (`defaults`, textures and presets are kept) |
| `reeftank/catalog/subscribe` | — | an event `{version}` each time a catalog release is installed |
| `reeftank/dosing/catalog` | `{section?, refresh?}` | the `water_tests` (default), `parameters` or `supplements` section of the ReefTech catalog, merged (built-in, pack, user layers), when a doser is driven (see *Third-party dosers*) |
| `reeftank/dosing/catalog/subscribe` | `{section?}` | an event `{version, updating}` each time that section changes |

`entities` gives the entity ids of the aquarium's own entities (§6), so the
card follows `event.<tank>_feeding` without guessing its name. `images` maps
each uploaded picture of the document (`views[].image`) to a URL signed for
the current user, valid `images_ttl` seconds; catalog pictures keep their
public catalog URL.

Pictures are uploaded over HTTP (admin only): `POST /api/reeftank/upload/<aquarium_id>`,
multipart field `file` → `{path, url, width, height}` (`url` signed, as above). The aquarium may not
exist yet: the editor gives a new aquarium its id before saving it.

### Services

| Service | Fields | Effect |
|---|---|---|
| `reeftank.feed` | `aquarium`, `source?` | Fires the feeding event (for feeders not in HA, scripts…) |
| `reeftank.livestock_add` | `aquarium`, `water?`, `species`, `count?`, `kind?`, `size_cm?`, `note?` | Adds to / creates an inventory line |
| `reeftank.livestock_remove` | `aquarium`, `line_id` or `species`, `count?` | Decreases a line (losses, rehoming); removes it at 0 |
| `reeftank.monitoring_configure` | `aquarium`, any field of `monitoring` (§18) | Changes the fields given |
| `reeftank.monitoring_reset` | `aquarium`, `channel?` | Forgets the history, of one measure or all |
| `reeftank.water_test` | `aquarium`, `parameter`, `value`, `at?` | Records a water test of a chemistry (`kh`, `ca`, `mg`, `k`, `sr`, `i`, `fe`, `no2`, `no3`, `po4`, `salinity`), now or at `at` |
| `reeftank.water_test_update` | `aquarium`, `parameter`, `at`, `value?`, `new_at?` | Corrects a recorded test, named by the date its chemistry sensor lists (to the second) |
| `reeftank.water_test_delete` | `aquarium`, `parameter`, `at` | Removes a recorded test (a test done wrong) |
| `reeftank.dose_advice` | `aquarium`, `parameter` | Response only: the last test of the chemistry, its trend and the doses advised from it (below). Records and changes nothing |
| `reeftank.dose_apply` | `advice` | Sends a proposed dose to its doser; the response tells how it ended |

`aquarium` is the aquarium's id, its name or its device id.

### What a water test answers

`reeftank.water_test` called with a response (`return_response`, or
`response_variable` in a script) answers with what to make of the result;
`reeftank.dose_advice` gives the same for the last test recorded. Called
without a response, `water_test` records as before and asks nobody.

```json
{ "aquarium": "a1b2", "name": "Reefer 425",
  "parameter": "i", "unit": "ppb",
  "value": 50.0, "at": "2026-12-08T10:00:00+00:00",
  "previous": { "value": 60.0, "at": "2026-12-01T10:00:00+00:00" },
  "delta": -10.0, "trend": "down", "latest": true,
  "advice": [
    { "id": "redsea:01JABC…:2:1765188000", "source": "redsea",
      "status": "proposal", "device": "ReefDose 4", "head": 2,
      "name": "Iodine", "unit": "mL/d",
      "current": 2.1, "proposed": 2.4, "limited": false } ] }
```

- `previous`, `delta` and `trend` compare the test with the one recorded
  before it (`null` for the first test of a chemistry). `trend` is `up`,
  `down` or `stable`, decided on the delta rounded to the digits the
  chemistry is shown with.
- `latest` is false for a back-dated test (an older `at` than the last one
  recorded): it gets its trend and no advice, since the dosers work from the
  latest test.
- `advice` holds one entry per dosing head regulated on that chemistry in
  that aquarium. `status` is `proposal` (dose `proposed` instead of
  `current`), `confirmed` (the current dose is right) or `suspect` (the
  result does not fit the history of the head: test again; `proposed` is
  `null`). `limited` says the change was capped by the head's own limit.
  The list is empty when no doser regulates the chemistry.

`reeftank.dose_apply` takes the `id` of an advice and answers
`{ "advice": "…", "applied": true, "status": "applied", "dose": 2.4,
"message": null }`. `status` is `applied`, `confirmed` (nothing to change),
`stale` (that proposal is no longer the pending one: a newer test, or it was
applied or dismissed meanwhile — ask the advice again), `unknown` (nobody
answers for this id) or `failed` (`message` says why). Called without a
response, a dose that was not applied raises an error instead.

### Dose advisors (how a doser plugs in)

Reeftank knows no doser and imports nothing from them. An integration that
regulates doses registers an *advisor* under its own domain in
`hass.data["reeftech_dose_advisors"]` (a dict it creates when missing), and
removes it when it unloads:

```python
hass.data.setdefault("reeftech_dose_advisors", {})["redsea"] = {
    "advise": async_advise,   # (aquarium_id, parameter) -> list[dict]
    "apply": async_apply,     # (advice_id) -> dict
}
```

- `advise` returns the advice of its heads regulated on `parameter` in the
  aquarium `aquarium_id` (the id the chemistry sensors carry in their
  `aquarium` attribute): `id` (a string of its own, naming that very
  proposal), `status`, `device`, `head`, `name`, `unit`, `current`,
  `proposed`, `limited`. It is called right after the test is recorded and
  must work from that test: it cannot rely on having seen the sensor change
  yet. An advice without `id`, with an unknown `status` or without both
  doses (unless `suspect`) is dropped.
- `apply` receives the `id` it gave (reeftank adds and strips the domain
  prefix) and returns `{"applied": bool, "status": …, "dose": …,
  "message": …}`. It must refuse (`stale`) an id that is not the proposal
  pending now, so a dose shown before a newer test is never applied.
- An advisor that raises, answers something else or takes more than 10 s
  (30 s to apply) is skipped and logged; the test is recorded and answered
  whatever the dosers do.

### Third-party dosers (Chihiros)

Reeftank drives the dosing pumps of either `chihiros` integration without
changing it (`doser/`): [TheMicDiet's](https://github.com/TheMicDiet/chihiros-led-control)
("themicdiet", a `set_dosing_schedule` service; before 2.0.0, a schedule
editor made of entities and its "save schedule" button) or [SH1FT-W's](https://github.com/SH1FT-W/chihiros) ("sh1ftw", a
`set_dosing_program` service and a "program" sensor). It finds them in the
registries (a device of the `chihiros` platform with a head's "dose now"
button: `pump_dose` for TheMicDiet, `dose` for SH1FT-W, which tells the
integration), maps their entities head by head from their unique ids
(`<address>_dosing_pump_<n>_…`) under TheMicDiet's keys (SH1FT-W's renamed:
`chihiros.Profile`), and attaches its own entities to the pump's device
(`Entity.device_entry`): the map (`doser_heads`), per head the supplement
(`doser_supplement`, a select of the supplements catalog), the program
(`doser_schedule`), the assisted dosing (the entities of a ReefDose head,
attribute `channel`) and two maintenance tasks.

- **Program** (`doser/schedule.py`): read and written in the shape of a
  ReefDose schedule (`type` single / hourly / timer / custom, `dd`, `days`
  1–7, `time`, `min`, `intervals`), so that the card edits it with the
  ReefDose editor. `capabilities` tell what the integration takes (SH1FT-W:
  no 24 hours, one custom period). The `doser_schedule` sensor gives the
  program, whether it runs and the capabilities; the `doser_schedule` service
  (`device_id`, `head`, `schedule`) validates it (the app's limits: 0.2 mL a
  dose, 24 doses a day) and sends it: `set_dosing_schedule`, or
  `set_dosing_program`; with TheMicDiet's before 2.0.0 (a head with a "save
  schedule" button, `ChihirosPump.has_editor`), the editor entities filled
  then "save schedule" (and the head switched on).
  What is read is the program Home Assistant sent (`saved_schedule` of
  TheMicDiet's schedule switch, `plan` of SH1FT-W's), never the draft of the
  editor. The pump has no read-back: for a head without one, the rises of its
  counter (`pump_dosed_today` less the manual doses of Home Assistant) are
  written down (`doser/observed.py`, 7 days in the store). Any of them, or the
  mode a legacy pump reports, makes the head `external`; the last whole day
  gives the estimate (`observed`). A day with a rise at an unknown time
  (restart, pump out of reach) is not a whole one. The estimate is never sent
  by the assisted dosing: a program must first be saved.
- **Regulation**: `doser/regulation_core.py` and `catalog_tables.py` are
  copies of ha-reefbeat-component (`scripts/sync_regulation_core.py`). Tests
  are the aquarium's own (re-read, suspect results flagged again each time),
  dosed volumes the pump's counter (`pump_dosed_today`, SH1FT-W's
  `device_today`); a dose is applied to the program of the head (its daily
  dose, or the timer volumes rescaled). The advisor registers under
  `reeftank`.
  The entities of a head whose mode is `off` are hidden in the entity registry
  (`doser/visibility.py`, `hidden_by: integration`), all but
  `regulation_mode`; those of an earlier version once (`regulation_hidden` in
  the store). `hidden_by: user` is never touched.
- **Supplement**: kept by reeftank (`DoserStore.supplements`, a catalog uid);
  choosing one sets the container size of the integration to the largest
  bottle it is sold in, and TheMicDiet's head name. While the assisted dosing
  is off it also sets the parameter (`supplement_target`: the verified
  `effects`, with the potency; else the `kind`, else the `short_name`, N being
  read as `no3` and P as `po4`; a mix sets nothing). Without one, the bottle
  is drawn from TheMicDiet's head name.
- **Catalog**: `dosing_catalog.py` sets up the `water_tests`, `parameters` and
  `supplements` sections of the [ReefTech catalog](https://github.com/Elwinmage/reeftech-catalog)
  (client `catalog_runtime.py`, `catalog_pack.py`, `catalog_conversion.py`
  and the snapshots `catalog_builtin_<section>/`, copied by reeftech-catalog's
  `scripts/sync_client.py`) when a pump is driven at start-up; a first pump
  found later reloads the entry. All are `by_section` (the plain
  `<config>/reeftank/catalog/` is the species catalog's) and answer on
  `reeftank/dosing/catalog` (`CatalogSpec.websocket`). Each load or update
  of the first two is installed into `catalog_tables`.
- **Translation keys**: the keys used (`TK_*` for TheMicDiet, `SH_*` for
  SH1FT-W, in `doser/chihiros.py`) are checked against the integrations'
  repositories by ha-reef-card's `scripts/check_third_party.py`. The `V1_*`
  ones, of the editor of TheMicDiet's before 2.0.0, are not: they are gone.

### Provided by `redsea` (separate repo)

`redsea/aquariums` returns, for every configured cloud account:

```json
[{ "provider": "redsea", "account": "me@example.com",
   "uid": "…", "name": "Aquarium 1",
   "system_model": "…", "system_series": "reefer", "system_type": "mixed-reef",
   "dimensions_cm": { "length": 121.92, "width": 60.96, "height": 40.64 },
   "water_volume": 80, "net_water_volume": 120, "measuring_unit": "gallons",
   "device_ids": ["<ha device id>", "…"],
   "feeding_entities": ["switch.…_feeding_1"] }]
```

`device_ids` is the join of the cloud `/device` list (`aquarium_uid`, `hwid`)
with the HA device registry, done server-side so the card does not repeat it.
`feeding_entities` are the aquarium's feeding shortcut switches, offered as
feeding sources.

## 6. Entities

Each aquarium is an HA **device** of `reeftank`; its entities are created and
removed with it (unique ids derived from the aquarium id).

| Entity | State | Attributes |
|---|---|---|
| `sensor.<tank>_fish` | Total fish count | `{species: count}`, `species_count` |
| `sensor.<tank>_corals` | Total coral count | `{species: count}`, `species_count` |
| `event.<tank>_feeding` | Timestamp of the last feeding | `event_type`: `feeder` / `shortcut` / `manual`; `source` |
| `sensor.<tank>_feedings_today` | Feedings since local midnight | — |
| `sensor.<tank>_water_monitoring` | `not_configured` / `learning` / `settling` / `paused` / `ready` | `learning_pct` |
| `sensor.<tank>_ph_24_h_mean` | Mean pH of the last 24 hours | — |
| `sensor.<tank>_ph_swing_24_h` | pH amplitude of the last 24 hours | — |
| `sensor.<tank>_orp_without_the_ph_effect` | ORP of the last hour, without the pH effect | — |
| `sensor.<tank>_kh_estimated` | KH between two tests, in dKH (§18) | `last_test` |
| `binary_sensor.<tank>_*` | The six alarms (§18); unknown while they cannot be told | Figures explaining each one |
| `switch.<tank>_pause_monitoring` | On during a pause; turns off by itself | `until` |
| `sensor.<tank>_water_volume` | `water_volume_l` (L), unknown when unset | `cloud` (the document's), `device_ids` (devices placed on the views) |
| `sensor.<tank>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_nh3`, `_nh4`, `_no2`, `_no3`, `_po4`, `_salinity`, `_o2` | Last test of the chemistry, in its unit (dKH, ppm, ppb, ppt, mg/L), or the newest measurement of its source (§ Measurement sources); unknown before either | `reef_parameter`, `aquarium`, `tested_at`, `measurements` (the recent tests), `source` (`test`, `sensor`), `source_entity`, `measured_at`, `cloud`, `device_ids` |

- The population history comes for free from the recorder on the count
  sensors.
- `water_volume` lets another integration find the volume of the tank a
  device belongs to without depending on reeftank: the redsea integration's
  ReefDose dose regulation takes the sensor whose `device_ids` hold the
  doser (or one of its heads), or whose `cloud` is the Red Sea cloud
  aquarium of the doser.
- `event.<tank>_feeding` is an `EventEntity`: its state *is* the last trigger
  time, restored across restarts, usable in automations.
- The chemistry sensors hold the tests entered by hand (`reeftank.water_test`,
  or the card; corrected or removed with `water_test_update` and
  `water_test_delete`), one sensor per chemistry and not per dosing head: the last 100
  tests of each are kept. Their name is the symbol of the chemistry (KH, Ca…),
  the same in every language; a reader finds them by the `reef_parameter`
  attribute rather than by their entity id. Like `water_volume`, they carry
  `cloud` and `device_ids`, so the redsea integration reads the chemistry of
  a ReefDose head here without depending on reeftank.

The catalog has its own device, *ReefTank catalog*:

| Entity | Role |
|---|---|
| `update.reeftank_catalog` | Installed and latest catalog release, release notes, *Install* |
| `button.reeftank_catalog_check_for_updates` | Checks for a new release right away (§14) |

## 7. Feeding pipeline

```
feeder entity change ─┐
redsea feeding switch ┼─► reeftank (dedup window) ─► event.<tank>_feeding
reeftank.feed service ┘                                   │
                                                          ▼
                                       card watches the entity state
                                                          │
                       particles fall from the matching feeding point(s)
                       fish attraction weighted by species `feeding_response`
                       effect decays over `duration_s`
```

- Triggers are handled **server-side**, so feedings are recorded even when no
  card is open.
- `dedup_s` merges triggers that fire together (feeder + feeding shortcut).
- The `source` attribute of the event selects the feeding point; without one,
  the first feeding point of the view is used.
- Food particles drift with the current flow.

## 8. Rendering pipeline

Layers, bottom to top:

1. **Background** — the view's photo in an `<img>` (free).
2. **Drawn decor** (only for regions marked `drawn`) — a `<canvas>` drawn
   once per picture size: inside the water quad, the water (depth gradient),
   the sand (its surface, from the front sand line back to the back one, and
   its section against the front glass) and the decor polygons filled with
   the rock texture, shaded by depth. Outside the drawn regions the canvas
   stays transparent, so the stand, the cabinet and the wall of the photo
   remain. Stone edges are roughened (`rough_outline`: seeded jitter along
   each side) so that an outline made of straight segments reads as rock;
   the sand lines are smoothed by a monotone cubic (`smooth_line`), which
   rounds the bumps without overshooting the traced points.
3. **Life canvas** — one `<canvas>`; every frame draws a single list sorted by
   descending `z`, mixing:
   - fish sprites,
   - coral sprites,
   - **decor cut-outs**: the background clipped by each decor polygon,
     pre-rendered once into an offscreen canvas. On a drawn region, the cut-out
     is taken from the drawn decor (background + overlay), so occlusion
     matches what is shown.

   A fish at `z = 0.7` is drawn before a decor at `z = 0.5`, hence hidden
   behind it — occlusion needs no special case. Far objects are drawn smaller
   and slightly blue-shifted (depth haze).
4. **Light tint** — `div`s with `mix-blend-mode`, clipped (`clip-path`) to
   the water quad: hue of the lamps, then a darkening **veil**.
   GPU-composited; updated only when the light state changes. It tints the
   fish and the drawn decor too, which is what real actinic light does.
5. **Glow** — fluorescent coral zones, drawn after the tint (§12).
6. **Elements** — Lit DOM: devices, entities (existing card elements and
   mapping format), hotspots. Not tinted.

Technology: **Canvas 2D**, no WebGL library (keeps the card's dependencies to
`lit` and `@mdi/js`).

Textures of the drawn decor are the view's `backdrop.rock` and
`backdrop.sand` (catalog `textures/` ids, §14). Without a choice, the first
catalog texture of the role is used; with an empty catalog, a small texture
generated by the card. `scale_cm` keeps the grain at the tank's scale.

## 9. Light

- Reuses `light_color()` / `is_dark()` from `rsled_program` / `rsled_beam`:
  the tank and the beam always agree, for G1, G2 and virtual LEDs.
- Several lamps → a **horizontal gradient** mixing each lamp's colour and
  intensity at its `x`; a **vertical gradient** darkens and blues the bottom.
- Intensity drives a darkening veil: `night_darkness × (1 − power)^1.6`.
  `render.night_darkness` is set per aquarium in the editor (*Aquarium* tab,
  0–95 %, default **55 %**): how dark the water gets with the lamps off. The
  default keeps the tank readable at night, as under moonlight; the cap at
  95 % keeps it from turning black. The bottom darkens a little more at night,
  in proportion.
- `photo_light` (`white` / `blue`) compensates the lighting baked in the
  photo, so a bluish photo does not turn purple.
- Optional **caustics** texture, modulated by intensity and flow; off by
  default (costly on tablets).
- The sump (or any water) can use any `light` entity, e.g. a refugium light.

## 10. Sprites and asset pipeline

### Why not APNG (or animated WebP, or video)

- No playback control: speed, pause or start frame cannot be set, so tail
  beats cannot follow the swimming speed.
- Browsers share one animation timeline per image resource: a shoal would beat
  its tails in perfect sync.
- Canvas `drawImage` of an animated image draws the first or the current
  frame depending on the browser — never the one you choose.
- VP9 video with alpha is not supported by Safari (iOS companion app).

### Chosen format: sprite sheet (atlas) + JSON descriptor

- Atlas: **WebP with alpha**, frames on a grid.
- Each fish computes its own frame: `frame = phase + t × speed_factor` —
  desynchronised and speed-linked.
- One decode, works everywhere, ~100 KB for 24 frames of 256×128.
- One resolution by default (frames of 256×128 for a fish, 256×256 for a
  coral, plenty for the size they are drawn at); `--hd` also writes a double
  resolution atlas, which the card does not use yet.

### Authoring

Atlases are built from generated clips by `scripts/build_atlas.py` of the
[reeftank-catalog](https://github.com/Elwinmage/reeftank-catalog) repository
(automatic mode, batches, loops, turn detection), and checked by its
`scripts/validate.py`: see its README. The same scripts build and check your
own species for `<config>/reeftank/catalog/`.

- `swim` loops; its rate follows the swimming speed.
- `idle` (optional) plays when the fish barely moves, at its own rate;
  `pingpong` suits clips generated as a forward-then-backward loop.
- `turn` (optional) plays once, from the drawn way to the other one; the card
  plays it as is or mirrored, and its length sets the turn duration
  (0.25–3 s).
- The card cross-fades for 0.15 s when a fish changes clip, which hides the
  small pose differences between clips generated separately.

### Descriptor

```json
{
  "id": "chromis_viridis",
  "kind": "fish",
  "scientific": "Chromis viridis",
  "atlas": { "1x": "chromis_viridis.webp" },
  "thumbnail": "thumb.webp",
  "frame": [224, 124],
  "columns": 8,
  "facing": "right",
  "length_frac": 0.857,
  "clips": {
    "swim": { "from": 0, "to": 23, "fps": 24, "loop": true },
    "turn": { "from": 24, "to": 31, "fps": 24, "loop": false },
    "idle": { "from": 32, "to": 43, "fps": 12, "loop": true, "pingpong": true }
  },
  "size_cm": [5, 8],
  "behavior": { "profile": "shoal", "depth": [0.2, 0.8], "band": [0.1, 0.7],
                "speed_cm_s": [4, 12], "turn_rate": 2.5,
                "shoal": { "cohesion": 1.0, "alignment": 0.8, "separation": 1.2 } },
  "night": "hide",
  "feeding_response": 1.0,
  "names": { "en": "Blue-green chromis", "fr": "Chromis vert" }
}
```

- `turn` is optional: without it, a turn is a horizontal squash from +1 to −1.
- `facing` tells which way the source frames look.
- `length_frac`: share of the frame width taken by the fish length (1 when
  absent): the card scales the frame so that the fish has its size in cm.
- `scientific`: `Genus species` (or `Genus sp.`), shown next to the common
  name in the editor and the catalog README.
- `thumbnail`: small picture for the editor's lists.
- `behavior.territory_cm` (optional): radius around the line's `home` the
  fish keep to; `behavior.burrow` (optional): the species lives in a burrow
  at its home (§11).

## 11. Fish behaviour

Lightweight boids, driven by the species profile:

| Profile | Example | Logic |
|---|---|---|
| `shoal` | Chromis viridis | Cohesion, alignment, separation with its kind |
| `cruiser` | Tangs | Open water, long paths |
| `benthic` | Mandarin | Perches on the decor and the sand; slow moves with stops |
| `hover` | Clowns | Stays around an anchor point |
| `sand` | Gobies, sand-sifting stars | Crawls on the sand surface, never leaves it |

- **Scale**: `dimensions_cm` + the water quad give `px/cm`, so `size_cm` is
  consistent with the photo.
- **Depth**: fish move in `z` too; scale and haze follow.
- **Sand**: the front and back sand lines of the view make a surface
  (`SandSurface`): at a given `u` and depth `z`, the sand height is
  interpolated between the front line and the back one. Swimmers keep above
  it; `sand` profiles walk on it; `benthic` ones perch on it or on the decor.
- **Home and territory**: a livestock line with a `home` (`[u, v, z]` in water
  space) keeps its fish within `behavior.territory_cm` of it (a default radius
  from the size when the species gives none). Placed in the editor's
  *Livestock* tab, on any view of the water.
- **Burrow** (`behavior.burrow`, e.g. *Valenciennea*, *Cryptocentrus*): the
  fish lives in a hole at its home. It switches between **in** (hidden),
  **peek** (head out, 32 % of the body) and **out** (swims within its
  territory, then comes back to the hole before going in), each for a random
  while; most of the day is spent in or peeking. It goes in at night, and
  comes out when food is dropped if it responds to feeding.
- **Night** (`is_dark()` of the water's lights, with a twilight ramp):
  `hide` (swim to the nearest decor, go behind it, fade), `hover`,
  `rest_bottom` (settle on the sand).
- **Flow**: speed entities add drift.
- **Feeding**: attraction to the feeding point / nearest particle, weighted by
  `feeding_response` (tang 1.0, chromis 0.8, mandarin 0.0…).
- **Seeded RNG** per aquarium, so a re-render does not teleport fish.
- Fixed simulation timestep, decoupled from the frame rate.

## 12. Corals

Fixed position, `size_cm`, `z`, and a **palette of 3–4 indexed colours**.

Each coral species has two atlases:

- `shade.webp` — luminance (grey levels) + alpha;
- `mask.png` — **lossless**; R, G, B = weights of colours 1, 2, 3; colour 4 =
  remainder. Weights allow soft transitions between zones.

`pixel = shade × Σ wᵢ × colourᵢ`, computed **once** (on load or palette
change) into a cached atlas; animation only blits.

Clips: `day` (loop), `close` (transition), `night` (loop); opening is `close`
played backwards. Animation speed follows the flow.

Optional `fluo` flag per colour: those zones are drawn after the tint and
glow under actinic light.

```json
{
  "id": "euphyllia_glabrescens",
  "kind": "coral",
  "atlas": { "shade": "euphyllia_glabrescens.shade.webp",
             "mask": "euphyllia_glabrescens.mask.png" },
  "frame": [256, 256],
  "columns": 8,
  "clips": {
    "day":   { "from": 0,  "to": 31, "fps": 12, "loop": true },
    "close": { "from": 32, "to": 47, "fps": 12 },
    "night": { "from": 48, "to": 55, "fps": 6,  "loop": true }
  },
  "palette": [
    { "default": "#2f8f3a", "fluo": false },
    { "default": "#9be564", "fluo": true },
    { "default": "#2a7fff", "fluo": true }
  ],
  "size_cm": [5, 20]
}
```

## 13. Editor

The Lovelace card editor only holds the aquarium choice, the start view, the
render level and an **"Edit the scene"** button opening a **full-screen
dialog** (the card editor panel is too narrow for outlining). The dialog is a
modal of its own, stacked above Home Assistant's card editor.

### Tabs

1. **Aquarium** — name, dimensions, the cloud aquarium it matches (via
   `redsea/aquariums` when loaded: dimensions, lamps, feeding shortcuts and
   device list filled in), preset, light the photos were taken under, render
   level, fish cap, fish size (`render.fish_scale`) and darkness of the water
   at night; delete.
2. **Views** — add a picture (upload or preset), then per water:
   - **outline** the water with a 4-corner quad;
   - **sand line**: front glass and back wall polylines; click to add a point
     (bumps), drag, double-click to remove;
   - **decor**: polygon tool (click points, double-click or Enter to close,
     drag vertices) and lasso (simplified with Ramer–Douglas–Peucker); depth
     preset front / middle / back (numeric `z` underneath);
   - **clickable zones** (hotspots) opening another view, drawn as a rectangle,
     with the lasso or as a polygon;
   - **background**: *draw this water instead of the photo*, rock and sand
     textures, and a preview of the drawn decor.
3. **Devices** — tree built from `hass.devices` + `hass.entities`, laid out
   like the target picker of the automation editor (floor → area → device →
   entity), with a search. A device is dropped as a thumbnail, or outlined on
   the picture with the same tools as a zone (a hotspot with `device_id`):

   ```
   Ground floor                      (floor)
     └ Utility room                  (area)
         └ RSLED-1100000             (device, sub-devices nested)
             ├ light.blue            (entity)
             └ sensor.white
   Garage                            (area without a floor)
   Unassigned                        (no area)
   ```

   The tree can be limited to the aquarium's areas plus the Red Sea devices of
   its cloud aquarium, with an "all areas" toggle. **Pointer Events**
   drag-and-drop (HTML5 DnD does not work on touch).
   - device → device thumbnail (existing card images), click opens
     `show_device`;
   - entity → existing card element (`common-sensor`, `switch`…).
4. **Light & flow** — assign lamps (devices or `light` entities) to waters and drag
   their `x`; pick the flow entities.
5. **Livestock** — fish and invertebrates (species from the catalog, count,
   size range, note, **home** placed on the picture); corals (species, size,
   palette, placed by click and drag on a view).
6. **Feeding** — feeding sources (feeder, shortcut, button…), merge delay and
   duration; feeding points on the picture, each for one source or any.
7. **Monitoring** — pH, ORP, room CO2 and KH tests entities, the entities
   telling a probe was calibrated, the entities pausing the analysis and the
   thresholds of the alarms (§18); shows the status of the monitoring and of
   its alarms.

Saving sends the whole document with the revision it was loaded at: if it
moved meanwhile (another editor), the save is refused with `conflict` rather
than overwriting.

## 14. Asset catalog

```
catalog/
  presets/
    reefer-425-g2/
      preset.json       # match keys, dimensions, views (images, quads, decor)
      front.webp
  fish/
    siganus_vulpinus/
      species.json
      siganus_vulpinus.webp
      thumb.webp        # small picture for the editor's lists
  corals/
    euphyllia_glabrescens/
      species.json
      euphyllia_glabrescens.shade.webp
      euphyllia_glabrescens.mask.png
      thumb.webp
  plants/
    anubias_barteri/
      species.json      # zone: background | midground | foreground |
                        # floating | epiphyte; atlas optional
  invertebrates/
    neocaridina_davidi/
      species.json      # role (detritivore, algae_eater, ...), movement
                        # (ground, glass, decor, sessile, swim)
  defaults/
    unknown_fish/       # picture of a species that has none: a black fish "?"
      species.json
      unknown_fish.webp
      thumb.webp
  textures/
    live_rock/
      texture.json      # {"role": "rock" | "sand", "image": "live_rock.webp",
                        #  "scale_cm": 30}: the picture covers 30 cm of tank
      live_rock.webp    # tileable
```

A species may have **no picture** yet: its descriptor has no `atlas` and the
catalog says `has_image: false`. The card then draws the fish of `defaults/
unknown_fish` (a black fish with a white "?") and offers to vote for the
species' picture. A species with a picture made from a single photo has
`degraded: true` and its `source` (author, license).

Folders are scanned on every `reeftank/catalog` call (no index to keep up to
date); a folder name is the entry id. Two catalogs are merged:

- the **downloaded** one, `/config/reeftank/pack/`, from the releases of
  [reeftank-catalog](https://github.com/Elwinmage/reeftank-catalog) (fish,
  corals, plants, invertebrates, default pictures and textures);
- the **user** one, `/config/reeftank/catalog/` (same layout), whose entries
  override downloaded ones with the same id.

Nothing from the catalog goes in the card's JS bundle.

### Catalog updates

Every release of reeftank-catalog holds a `manifest.json` (format, version,
minimum integration version, notes, and per entry: version, sha256, size,
archive name) and one zip archive per entry.

- **`update.reeftank_catalog`** (device *ReefTank catalog*) shows the
  installed and the latest release, with its notes. The latest release is
  checked every 12 hours (`…/releases/latest/download/manifest.json`, no API
  rate limit).
- **`button.reeftank_catalog_check_for_updates`** (same device, *Check for
  updates*) checks right away; a release found is installed at once when
  automatic updates are on.
- **Automatic** by default: a new release is installed as soon as it is seen.
  *Settings → Devices & services → ReefTank → Configure* turns it off; the
  entity then waits for *Install*.
- **Incremental**: only the entries whose sha256 changed are downloaded; the
  others are copied from the installed pack.
- **Safe**: archives are checked (size and sha256 from the manifest, flat file
  names, `json`/`webp`/`png` only, bounded sizes, a descriptor that parses),
  the new pack is prepared next to the old one, then put in its place in one
  move: an interrupted update leaves the previous pack untouched.
- A release needing a newer integration (`min_integration`) is not installed;
  the entity says so.
- A pack whose files are missing (a backup restored without it, a folder
  deleted by hand) counts as not installed, and is downloaded again.
- Cards refresh their catalog when a release is installed
  (`reeftank/catalog/subscribe`).

A preset is matched to a cloud aquarium on its model, then its series, then
its dimensions (±3 cm):

```json
{
  "name": "Reefer 425 G2+",
  "match": { "provider": "redsea", "models": ["Reefer 425 G2+"], "series": ["reefer"] },
  "dimensions_cm": { "length": 121.9, "width": 60.9, "height": 50.8 },
  "views": {
    "front": {
      "name": "Front",
      "image": "front.webp",
      "regions": [{ "water": "main", "quad": [[0.1, 0.1], [0.9, 0.1], [0.9, 0.6], [0.1, 0.6]] }]
    }
  },
  "default_view": "front"
}
```

## 15. Performance budget

Target: low-end wall tablets.

- 30 fps cap; fixed simulation step.
- Paused when off-screen (`IntersectionObserver`) or tab hidden
  (`visibilitychange`).
- `prefers-reduced-motion` respected; per-card "animations off" option.
- `devicePixelRatio` capped (e.g. 2).
- `render.max_fish` cap (default 30); caustics off by default.
- Decor cut-outs and recoloured coral atlases pre-rendered and cached.
- Canvas resized through `ResizeObserver` only.

## 16. Development

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc \
       --cov-report=term-missing           # 100 % expected
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python scripts/check_translation.py
python scripts/gen_readme.py               # README.md + doc/<lang>/README.<lang>.md
```

`pre-commit` runs all of these (plus hassfest and the MDI icon check) and
writes `badges/coverage.svg`. The suite runs against the Home Assistant
version pinned by `requirements.test.txt` and stays compatible with the
2026.10 API (schemas from `probatio`, `async_get_devices`).

## 17. Open points

- **Corals**: realistic sprites with growth stages (tiny / medium / big)
  following the age of the coral; more species in reeftank-catalog.
- **Red Sea preset pictures** (`catalog/presets/`): redistribution rights of
  Red Sea product photos to be checked; fallback on own photos or drawn
  renders. (Fish, coral and texture assets are produced by the project, under
  CC BY 4.0 in reeftank-catalog.)
- **Caustics** (`render.caustics`): stored, not drawn yet.
- **Double-resolution atlases** (`--hd`): built, not used by the card yet.
- **Multiple cloud accounts** with the same aquarium name: disambiguation in
  the picker.

## 18. Monitoring

Compares a tank with its own recent history. pH and ORP vary too much from one
tank to another for universal limits, so every alarm reads "not as usual".

| Part | Role |
|---|---|
| `analysis.py` | The rules. Pure (no Home Assistant object), run in the executor (about 10 ms for 16 days of three measures) |
| `monitoring.py` | Sampling, history, pause, calibrations, publication to the entities |
| `monitoring` in the aquarium document | Settings: entities and thresholds |
| `.storage/reeftank.monitoring` | History, latched alarms and last report |

The history has its own `Store` rather than a place in the document: it changes
every five minutes, and each document save bumps `revision`, which would turn
every open editor into a conflict.

### Settings

```json
"monitoring": {
  "ph_entity": "sensor.tank_ph", "orp_entity": "sensor.tank_orp",
  "co2_entity": "sensor.room_co2",
  "kh_entity": "sensor.reefdose_head_2_last_measurement",
  "ph_calibration_entity": "sensor.tank_ph_last_adjustment",
  "orp_calibration_entity": "sensor.tank_orp_last_adjustment",
  "pause_entities": ["switch.ph_probe_maintenance"],
  "sources": {"nh3": "sensor.reef_ammonia_nh3", "o2": null},
  "learning_days": 14, "ph_base_drop": 0.1, "ph_swing_pct": 50,
  "ph_profile_band": 0.05, "ph_profile_hours": 4,
  "orp_drop_mv": 30, "orp_drop_hours": 12,
  "kh_change_max": 0.5, "pause_hours": 6
}
```

Any numeric entity will do: `reeftank` still knows nothing of a vendor. With
`redsea`, the pH and ORP sensors of a ReefSense probe are polled every 60 s, and
the calibration entity is its `last_adjustment` timestamp, updated on pH and ORP
alike. The per-probe maintenance switch exists for pH, not for ORP: an ORP
cleaning goes through the pause switch.

### Samples

One sample of each measure every 5 minutes, on a grid (`Series`: a first slot
and a list of values, `null` for a gap), kept for `learning_days` + 2 days.

Windows: the *last 24 hours* are judged against the *baseline*, the
`learning_days` before them. A window is trusted from 70 % of its samples. The
baseline is ready once the oldest sample is `learning_days` old. Isolated
outliers are removed before any statistics.

### Alarms

| Alarm | Rule |
|---|---|
| `ph_base_low` | Baseline median − 24 h mean > `ph_base_drop` |
| `ph_swing_high` | 24 h amplitude (P95 − P5) above the median daily amplitude by `ph_swing_pct` % (and 0.02 at least) |
| `ph_profile_off` | The last `ph_profile_hours` hours all leave the usual hour-of-day shape, by the largest of `ph_profile_band` and 3 σ |
| `orp_low` | Hourly compensated ORP below the baseline median by `orp_drop_mv` for `orp_drop_hours` |
| `probe_suspect` | One of the reasons below |
| `kh_fast_change` | The last two KH tests, 14 days apart at most, differ by more than `kh_change_max` |

- Hours of the day are local: lights follow the clock, daylight saving included.
- The shape of the day is taken on detrended hours (minus the centred 24 hours),
  so that a slow drift does not read as a disturbed day.
- `ph_base_low`, `ph_swing_high` and `orp_low` clear at 80 % of their threshold,
  so that they do not flap.
- An alarm is `None` (unknown) while learning, paused, or without enough recent
  samples.

Probe reasons, per probe (`probes` attribute): `missing` (no value for 2 hours),
`frozen` (one value for 12 hours), `spikes` (3 outliers or more in a day), `step`
(a jump between two samples: 0.2 pH, 40 mV), `decoupled` (pH and ORP usually
correlate at |r| ≥ 0.5, and did not for two days in a row, pH moving by 0.05 at
least). They need no baseline except `decoupled`: a broken probe must be seen
while learning, or the tank would learn a wrong normal.

### ORP compensation

ORP moves against pH during the day. The slope is learned on the hourly
variations of the baseline (the last 24 hours are left out: what is judged must
not teach what is usual), then `ORP − slope × (pH − baseline pH)` is what is
compared. Below |r| = 0.3 the slope is noise and ORP is used as it reads. A hub
compensating ORP itself gives a positive slope, learned the same way.

### KH and CO2

pH does not measure KH: `pH ≈ constant + log10(KH / CO2)`, and the CO2 of the
room moves it as much. So `ph_base_low` alone says "test KH", not "KH dropped".
What is measured narrows it down, both as the pH drop it would explain:

- CO2: `log10(CO2 24 h / CO2 baseline)`;
- KH: `log10(KH of the baseline tests / last test)`, from a test less than 3 days
  old. Without one, `kh_test_due` asks for it.

| `cause` | Meaning |
|---|---|
| `kh` | The tests explain half of the drop at least, and more than the CO2 |
| `co2` | The CO2 explains half of the drop at least |
| `probe` | Both were measured and neither moved: the reading did |
| `other` | One of them is measured and does not explain it |
| `unknown` | Neither is measured |

`kh_entity` is any numeric entity in dKH (or without a unit), such as the
`regulation_last_measurement` sensor of a `redsea` dosing head. Its `measurements`
attribute, when it has one, gives the tests with their dates, leaving out those
flagged `suspect`; otherwise each new value is a test. A head regulating another
parameter gives ppm, and is ignored. Tests are not samples: they need no baseline
and stay valid during a pause. The last 100 are kept.

### Measurement sources

A chemistry can also be measured by an entity of another integration, such as
a Seneye monitor in the water (a reading every 30 minutes). Its chemistry
sensor then shows the newest of the last recorded test and of that
measurement: `source` says which (`test` or `sensor`), `measured_at` when the
entity was last updated. The tests are kept apart: `measurements` lists the
recorded tests only, and the measurements are not filed as tests (the recorder
keeps the sensor's history). It is converted to the unit of the chemistry
when the entity reads in another one (ppb, ppm, mg/L). The state is what `redsea` reads for a ReefDose
head: give a source to a regulated chemistry (KH, Ca...) only when its readings
are worth dosing on.

`sources` maps a chemistry to its entity. A chemistry left out is linked
automatically to a device placed on a view of the aquarium whose integration
is known, by the unique id suffix of its entity: for the
[seneye](https://github.com/krisrice1990-alt/seneye) integration, `nh3`,
`nh4` and `o2` (pH and temperature are not chemistries: give the Seneye pH as
`ph_entity` to monitor it). The first placed device wins. `null` turns the
source of a chemistry off, automatic link included.

`kh_estimated` needs a test less than 14 days old and the CO2:
`last test × 10^(pH − pH at the test) × CO2 / CO2 at the test`, on 24-hour means
so that the daily cycle cancels out. It is a trend to compare with the next test,
not a measure, and no alarm uses it.

### Calibrations and pauses

A change of the calibration entity means the probe was out of the water, and now
reads differently. The last 2 hours of that probe are dropped; for 24 hours
(`settling`) only `probe_suspect` is judged; then the difference between the days
around the calibration shifts the older samples, so that a calibration does not
cost two weeks of learning. Without enough readings around it, the measure learns
again.

A pause leaves gaps. The pause switch ends by itself after `pause_hours`:
forgotten after a cleaning, it would otherwise silently turn the alarms off.

Changing a measure's entity forgets its history.

### Limits

- A slow drift enters the baseline: after half of `learning_days`, a lower level
  has become the usual one. The alarms see changes, not bad levels.
- Readings taken during a calibration are only recognised afterwards, through
  the calibration date, and only with a calibration entity set.
- A KH alarm comes at the pace of the tests: it confirms, it does not detect.

## 19. House View

[House View](https://github.com/Elwinmage/ha-house-view-component) (integration
`house_view` and its card) draws the home in 3D on a dashboard. It shows the
aquariums of reeftank on their tank, with nothing declared on either side:
reeftank knows nothing of House View, which only uses what §5 and §6 already
give to any card.

| What House View does | What it reads or uses |
|---|---|
| Lists the aquariums when its editor offers to add one | `reeftank/aquarium/list` (`id`, `name`); no answer means no reeftank, and only its other zones are offered |
| Sizes the zone of an aquarium | `dimensions_cm` of the document (`reeftank/aquarium/get`): `length` × `height` for a zone on a wall (the front), `length` × `width` on a floor (the top). Without dimensions the zone is sized by hand |
| Offers the view shown on the zone | `views` of the document, `default_view` first |
| Draws the aquarium on its zone, and in a window on a tap | A `reef-aquarium-card` element of ha-reef-card, configured with `{aquarium, view?}`: the card subscribes to the aquarium as on a dashboard (`reeftank/aquarium/subscribe`), at the render level of the aquarium |
| Counts the alarms of the tank on its alarm badge | The six `binary_sensor.<tank>_*` of §18: their device class is `problem`, the kind House View collects by itself |

- The aquarium card is the one of the dashboards: a change saved in its scene
  editor shows in House View at once, and the picture on the zone can be
  switched off per zone (the zone then only opens the window).
- Without ha-reef-card the zone stays, and House View says the card is missing.
- In the demo home of House View the entities are simulated, but the aquarium
  card is given the real `hass`: its devices and entities are not part of the
  simulated home.

A demo of House View: <https://youtu.be/MyXz5AVbtJI>.
