# Unreleased

- Chihiros pumps: support for version 2.0.0 of
  [TheMicDiet's integration](https://github.com/TheMicDiet/chihiros-led-control),
  which removed its schedule editor entities. A program is sent with its
  `chihiros.set_dosing_schedule` action, and the days of the program are read
  from their new format (they were read as every day). The versions before go
  on working through their editor.
- Assisted dosing of the Chihiros pumps: as for the ReefDose, the proposed dose
  now follows the trend of the tests, extended to the next one, and the potency
  weighs less. A stable value in its range keeps its dose; one about to leave it
  gets a small change; the correction is spread over the usual time between two
  tests instead of 3 days.
- Chihiros pumps (ha-reef-card #135): the assisted dosing entities of a head
  (19 per head) are hidden while its assisted dosing is off; only
  `regulation_mode`, which turns it on, stays. Hidden, not disabled: they keep
  their state and ha-reef-card goes on using them. Those already registered
  are hidden once, at the first start; an entity you hide yourself stays
  hidden.
- Chihiros pumps: the supplement chosen for a head sets the regulated
  parameter while the assisted dosing is off (LCA Nitrogen: NO3, no longer KH),
  and the potency when the catalog has it from the label. A head in use keeps
  its settings, but for a potency never set.
- Chihiros pumps (ha-reef-card #135): a head programmed in the Chihiros app was
  shown with a program it does not have, the defaults of the schedule editor
  (1 mL at 09:00). The program read is now the one Home Assistant sent, never
  a draft. The pump cannot give a program back: a head dosing without one is
  `external`, and after a whole day its program is estimated from the pump's
  counter (`observed`: volume, times to about 5 minutes, days seen).
- Chihiros pumps: new sensor per head, `doser_daily_dose`, for both
  integrations.
- Assisted dosing of the Chihiros pumps: new number `regulation_reagent_left`
  (**Left in the 1 mL syringe**) next to the reagent used. Type what is left in
  the syringe after the titration; both numbers follow each other.
- Seneye monitors (ha-reef-card #136): new chemistries `nh3` (free
  ammonia, ppm), `nh4` (ammonium, ppm) and `o2` (dissolved oxygen, mg/L),
  each a sensor and a `water_test` option, without regulation (no ReefDose
  head can be set to them); their reference bands come with the parameters
  catalog.
- Measurement sources: a chemistry can follow an entity of another
  integration (`monitoring.sources`, `{chemistry: entity_id | null}`). Its
  sensor shows the newest of the last test and of that measurement, with
  `source`, `source_entity` and `measured_at` attributes. A Seneye placed on
  a view of the aquarium is linked by itself (NH3, NH4, O2 of the
  [seneye](https://github.com/krisrice1990-alt/seneye) integration, left
  unchanged); `null` turns a source off.
  A measurement is converted to the unit of the chemistry (ppb, ppm, mg/L):
  the NH4 of a Seneye comes in ppb unless its options say ppm.

- Chihiros dosing pumps (ha-reef-card #135): ReefTank drives the pumps of
  either `chihiros` integration without changing it,
  [TheMicDiet's](https://github.com/TheMicDiet/chihiros-led-control) or
  [SH1FT-W's](https://github.com/SH1FT-W/chihiros) (found by their entities,
  whichever is installed). On the pump's device it adds:
  - `doser_heads`: the map of the pump's entities, head by head, under the
    same keys whatever the integration (the head is only in their unique ids,
    which ha-reef-card cannot read);
  - per head, `doser_supplement`: the supplement, chosen in the supplements
    catalog (a select, like the Reefdoser EVO of aquamedic); choosing one sets
    the container size of the integration to the largest bottle it is sold
    in. Without one, the bottle is drawn from the name of the head in
    TheMicDiet's integration;
  - per head, `doser_schedule`: its program in the shape of a ReefDose
    schedule (single, 24 hours, timer, custom, the days), what its
    integration can program, and the new `doser_schedule` action sending one
    (TheMicDiet's schedule editor and its "save schedule", or SH1FT-W's
    `set_dosing_program`), checked against the app's limits;
  - per head, the **assisted dosing** of the ReefDose (same entities, same
    computation, `doser/regulation_core.py` and `catalog_tables.py` copied
    from ha-reefbeat-component by `scripts/sync_regulation_core.py`): tests
    are the aquarium's own (the aquarium the pump is placed on, or the only
    one), dosed volumes the pump's counter, a dose applied to the program of
    the head (its daily dose, or the timer doses rescaled). Offered to
    `water_test` / `dose_advice` / `dose_apply` like the other dosers;
  - per head, two **maintenance tasks** (calibration, every 4 weeks, done by
    itself when the pump reports a calibration; tube replacement, every
    6 months), with the `reef_role` contract of the ReefTech integrations.
- ReefTech catalog: as soon as a doser is driven, ReefTank downloads the
  **water tests**, **parameters** and **supplements** sections and keeps them
  up to date (*ReefTank dosing catalog* device: an update entity per section,
  automatic updates switch, *Update now* button; websocket
  `reeftank/dosing/catalog`), like redsea and aquamedic. The built-in
  snapshots serve before the first download and offline. A first pump found
  after start-up reloads the entry to set them up.
- New platforms: number, select, date.

# v1.5.0

- Water tests: `water_test` can answer. Called with a response, it returns
  the trend of the result against the previous one (value, date, delta,
  `up`/`down`/`stable`) and the dose each doser in assisted dosing proposes
  from it (current dose, proposed dose, or "suspect result, test again").
  Called as before, nothing changes.
- New `dose_advice` action (the same answer for the last test recorded,
  without recording anything) and `dose_apply` (sends a proposed dose to its
  doser, by the id returned with the proposal; a proposal that is no longer
  the pending one is refused).
- Dosing integrations plug in by registering an advisor in
  `hass.data["reeftech_dose_advisors"]` (technical reference, §5): reeftank
  still imports nothing from them, and works the same without any.

# v1.4.0

- Water tests: new `water_test_update` and `water_test_delete` actions, to
  correct (value and/or date) or remove a recorded result, named by its
  chemistry and the date the chemistry sensor lists (to the second). The
  reef card's test history offers edit and delete for reeftank results too.

# v1.3.0

- Water tests: new `no2` chemistry (nitrite, ppm), like the others a
  sensor of its own and an option of the `water_test` action. It has no
  regulation entry in the catalog, so no ReefDose head can be set to it.

# v1.2.0

- Freshwater and brackish aquariums: new `water_type` on the aquarium
  document (`marine`, `freshwater`, `brackish`; `marine` by default, so
  existing aquariums do not change). `reeftank/aquarium/list` returns it and
  the water volume sensor carries it as an attribute.
- `reeftank/catalog` takes an optional `water_type`: only the species living
  in that water come back.
- Catalog: new kinds `plants` and `invertebrates`, and `defaults` (the default
  "?" fish shown for a species without picture). A species without picture
  says `has_image: false`.
- A water of an aquarium may hold `plants`.
- The catalog pack accepts these kinds: a release that holds them needs this
  version (`min_integration` of its manifest).

# v1.0.0

- Water monitoring: pH and ORP (and optionally the CO2 of the room) sampled
  every 5 minutes from any entity, and compared with the tank's own last 14
  days. Alarms: pH below its usual level, wider pH swing, disturbed day
  pattern, ORP below its usual level (pH effect removed), suspect probe.
- `sensor` entities for the status, the 24 h pH mean and amplitude and the
  compensated ORP; `switch` to pause, ending by itself.
- Calibrations recognised from a date entity: readings around it dropped, the
  history carried over to the new level.
- KH tests, when an entity gives them (the last measurement of a ReefDose head,
  for instance): `cause` of the pH alarm tells the KH, the CO2 and the probe
  apart; alarm when two tests differ too much; estimated KH with the CO2.
- A hotspot opens a view (`goto`) or a device (`device_id`).
- Elements: `hide_label` and `text_color`, for the text of an entity.
- `render.fish_scale`: size of the fish against the tank, over their real size.
- Services: `reeftank.monitoring_configure`, `reeftank.monitoring_reset`.
- Uploaded pictures are private: served through signed URLs that the card
  renews (`reeftank/images/sign`), no longer as public static files.

# v0.1.1

- Aquarium documents: new optional `water_volume_l`, the net water volume in
  litres (tank and sump, without rock and sand).
- New `sensor.<aquarium>_water_volume` (L, unknown until set), with the
  document's `cloud` and the devices placed on its views (`device_ids`) as
  attributes: the redsea integration's ReefDose dose regulation reads the
  volume of a doser's tank from it.

# v0.1.0

First version.

- Aquarium documents (waters, views, decor, elements, hotspots, livestock,
  corals, feeding sources), validated and stored in `.storage/reeftank`,
  with revisions to refuse overwriting a newer document.
- Background pictures uploaded over HTTP, normalised (orientation applied,
  metadata stripped, long edge capped, WebP) and cleaned up when no longer
  used.
- Asset catalog: the species downloaded from the
  [reeftank-catalog](https://github.com/Elwinmage/reeftank-catalog) releases
  (`<config>/reeftank/pack/`) plus `<config>/reeftank/catalog/`, merged (user
  entries win). No species ship with the integration.
- Catalog updates: `update.reeftank_catalog` checks the latest release every
  12 hours and installs it automatically (option to install on demand);
  incremental (sha256 per entry), checked archives, atomic swap, minimum
  integration version honoured, pack downloaded again when its files are
  missing. `reeftank/catalog/subscribe` tells the cards.
- Ids start with a letter (an all-digit id is reordered by JavaScript).
- WebSocket API: list, get, subscribe, save, delete, catalog.
- One device per aquarium: fish and coral count sensors (count per species
  as attributes), feedings of the day, feeding event.
- Feeding sources watched server side, merged within a delay.
- Services: `reeftank.feed`, `reeftank.livestock_add`,
  `reeftank.livestock_remove`.
- Sprite atlases are built by `scripts/build_atlas.py` of reeftank-catalog.
- Works with Home Assistant 2026.10: schemas from probatio when it is
  there (voluptuous before), `StaticPathConfig` from `http.server`, devices
  looked up without the deprecated `async_get_device(identifiers=...)`
  (`compat.py`).
- `button.reeftank_catalog_check_for_updates`: checks for a new catalog
  release on demand.
- Textures (rock, sand) in the catalog, for the drawn decor of the card.
- Documentation in 8 languages (README generated by `scripts/gen_readme.py`),
  part of the ReefTech ecosystem; the technical reference moved to
  `doc/en/technical.md`.
- `render.night_darkness`: darkness of the water with the lamps off, set per
  aquarium (0–0.95, default 0.55).
