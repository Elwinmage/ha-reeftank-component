# Unreleased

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
