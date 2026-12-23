# ReefTank 🐟
> Onderdeel van het [**ReefTech-projectecosysteem**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/nl/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech is het aquariumdeel van [**ElwinTech**](https://elwinmage.github.io/elwintech/nl/) — het hele huis in Home Assistant, met zijn geanimeerde 3D-weergave.
<p align="center">
  <img src="https://github.com/Elwinmage/ha-reeftank-component/raw/main/icon.png"  width="50%"/>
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

# Beschikbare talen: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/it/README.it.md) <img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pt/README.pt.md)

Home Assistant-integratie achter de **aquariumkaart** van [ha-reef-card](https://github.com/Elwinmage/ha-reef-card): een levend beeld van uw bak, verlicht door uw echte lampen, bevolkt met geanimeerde vissen en koralen, met uw apparaten en entiteiten erop.

Ze bewaart de aquaria, hun afbeeldingen en hun bezetting, legt de voederingen vast en houdt de soortencatalogus bij. Niets merkgebonden: ze werkt met Red Sea, Aqua Medic of elk ander apparaat dat Home Assistant kent.

<p align="center">
  <img src="../../doc/img/preview.webp" width="80%" alt="De aquariumkaart"/>
</p>

De aquariumkaart in actie:

[![Bekijk de video](https://img.youtube.com/vi/ZtYobmQZf9k/0.jpg)](https://www.youtube.com/watch?v=ZtYobmQZf9k)

<!-- ecosystem:start -->

## Verwante projecten

De ReefTech-projecten grijpen in elkaar: de integraties brengen uw apparatuur in Home Assistant, de kaart toont en bedient ze, en de back-up houdt alles draaiend tijdens een stroomuitval. Elk werkt ook op zichzelf.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Project</th>
    <th>Rol</th>
    <th>Werkt samen met</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Red Sea ReefBeat-apparaten, lokaal aangestuurd zonder cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun en ReefWave.<br />blueprint met meldingen voor afwijkende modi, kalibraties en lage accu. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Aqua Medic-pompen via de Gizwits-cloud-API: EcoDrift- en SmartDrift-stromingspompen, DC Runner opvoer- en afschuimerpompen, Reefdoser EVO 1, EVO 3 en EVO 5 doseerpompen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>VSON automatische voederautomaten via de VSON-cloud-API: de WP8621-voederautomaat (voeren, accu, waarschuwing bij weinig voer) en generieke detectie van elk ander VSON-apparaat. De WP8621 kan ook volledig lokaal draaien op ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Schoonmaak- en slijtageopvolging voor apparatuur die Home Assistant niet kan uitlezen: stromingspompen, opvoerpompen, eiwitafschuimers, reactoren, alles wat u met de hand onderhoudt.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interactieve grafische weergave van elk apparaat op uw dashboard, en de enige manier om geavanceerde schema's te bewerken. Leest de drie integraties via het gedeelde <code>reef_role</code>-contract, zonder configuratie aan de kaartzijde. Tekent ook de energiestromen van reefbeatEnergyBackup. De aquariumkaart brengt uw bak tot leven met ha-reeftank-component.</td>
    <td>alle vier de integraties, en ha-reeftank-component voor het aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><b>ha-reeftank-component</b><br /><i>(deze repository)</i></td>
    <td>Een levend beeld van uw bak op het dashboard: uw foto, verlicht door uw echte lampen, met geanimeerde vissen en koralen, en uw apparaten en entiteiten erop. Bewaart de aquaria en hun bezetting, legt de voederingen vast.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Vissen, koralen en texturen van de aquariumkaart, gedownload en bijgehouden door ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In ontwikkeling.</b> Een 3D-geprinte kamer en een ESP32-S3-camera die colorimetrische watertests (nitraat, nitriet, jodium…) lezen in plaats van het oog, zelfstandig of vanuit Home Assistant. Waarden vastgelegd in ha-reeftank-component, met hun trend en de dosis die een ReefDose, Reefdoser EVO of Chihiros-pomp in geassisteerd doseren ervan voorstelt, toegepast na uw ja.</td>
    <td>ha-reeftank-component, en ha-reefbeat-component of ha-aquamedic-component voor geassisteerd doseren (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><a href="https://github.com/Elwinmage/reef-co2-scrubber"><b>reef-co2-scrubber</b></a></td>
    <td>🚧 <b>In ontwikkeling.</b> Een 3D-geprinte CO₂-scrubber met recirculatie (natronkalk): de lucht uit de beker van de afschuimer gaat weer door de natronkalk in plaats van de kamer in. Met een waterafscheider en opvolging in Home Assistant: verbruik van de natronkalk gezien door een camera, luchtstroom en niveau van de afscheider, een eigen Lovelace-kaart en een blueprint voor de drie meldingen.</td>
    <td>zelfstandig: de Lovelace-kaart en de blueprint zitten erbij</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Automatiserings-blueprints voor het hele ecosysteem: achterstallig onderhoud gevonden via het <code>reef_role</code>-contract, apparaten die onbereikbaar zijn geworden, een periodieke verwarmertest en relaisbewaking. Acht talen.</td>
    <td>alle vier de integraties</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Accuback-up bij stroomuitval. Een 24V LiFePO₄-pakket aangestuurd door een Raspberry Pi, met de pompsnelheid die geleidelijk zakt met de laadtoestand.</td>
    <td>zelfstandig, of samen met ha-reefbeat-component en ha-reef-card</td>
  </tr>
</table>

Alles staat samen gedocumenteerd op de [ReefTech-projectpagina](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Functies

- **Uw foto, levend**: omlijn het water op een foto van uw bak, de kaart brengt het tot leven
- **Echt licht**: het water krijgt de kleur en de sterkte van uw lampen (ReefLED of elke `light`), 's nachts gedimd maar leesbaar
- **Vissen en koralen** uit de [ReefTank-catalogus](https://github.com/Elwinmage/reeftank-catalog): scholen, openwaterzwemmers, zandbewoners, grondels die uit hun hol kijken, koralen die meewiegen met de pompen
- **Diepte**: vissen zwemmen achter de omlijnde stenen en rusten 's nachts op het zand
- **Getekende bak**: geen mooie foto van het water? Teken het (water, zand, steentexturen) en houd de rest van de foto
- **Apparaten en entiteiten** als miniaturen op de afbeelding geplaatst, of erop omlijnd, klikbaar; zones die een andere afbeelding openen (de sump in de kast)
- **Voederen**: voederautomaten, Red Sea-snelkoppelingen of een dienst leggen elke voedering vast; de vissen haasten zich naar het voederpunt
- **Inventaris**: aantal vissen en koralen als sensoren, met hun geschiedenis
- **Zee-, zoet- of brakwater**: kies het water van uw bak, de editor biedt alleen de soorten aan die erin leven
- **Watertests**: KH, Ca, Mg, NO3, PO4… ingevoerd via de kaart, een dienst of [reef-colorimeter](https://github.com/Elwinmage/reef-colorimeter), die het flesje in plaats van het oog afleest, per parameter bewaard als sensoren met hun geschiedenis
- **In uw huis**: met [House View](https://github.com/Elwinmage/ha-house-view-component) verschijnt het aquarium live op zijn plek in de 3D-weergave van uw woning

## Installatie

### Directe installatie

Klik hier om de repository direct in de Marketplace te openen en klik op "Installeren": [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Elwinmage&repository=ha-reeftank-component&category=integration)

### Zoeken in de Marketplace

Of zoek naar "ReefTank" in *Instellingen > Marketplace*. Op een Home Assistant ouder dan 2026.11 werken dezelfde stappen in HACS.

Voeg daarna de integratie toe (één vermelding, niets te configureren; met HACS op een oudere Home Assistant eerst herstarten): [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=reeftank)

De aquariumkaart zelf komt met [ha-reef-card](https://github.com/Elwinmage/ha-reef-card), dat u ook installeert.

## Aan de slag

1. Voeg een **Reef Aquarium Card** toe aan een dashboard (`custom:reef-aquarium-card`).
2. Maak in de editor een aquarium aan (**New aquarium**), daarna **Edit the scene**.
3. **Views**: upload een foto van uw bak, omlijn het water, trek de zandlijn en de stenen over.
4. **Devices** en **Light & flow**: zet uw apparaten en entiteiten op de afbeelding, plaats uw lampen.
5. **Livestock**: voeg uw vissen en koralen toe en sla op.

Van de foto naar de levende bak, elk in ongeveer twee minuten: het water en de rotsen omlijnen, bewoners en apparaten toevoegen, de lampen volgen, en daarna de bak in House View. Een zoetwaterbak:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-freshwater.webp" width="800" alt="Een zoetwaterbak gemaakt van een foto"/>

… en een rif van 2000 L:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-reef.webp" width="800" alt="Een rif van 2000 L gemaakt van een foto"/>

De kaartconfiguratie bevat alleen het id van het aquarium; al de rest bewaart de integratie:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2        # set by the card editor
view: front           # optional
render: static        # optional: static, light or full
```

## De scène-editor

Een schermvullend venster, geopend vanuit de kaarteditor, met zeven tabbladen (de kaart is nog niet in het Nederlands vertaald):

| Tabblad | Wat u er doet |
|---|---|
| **Aquarium** | Naam, water (zee-, zoet- of brakwater), afmetingen, het bijbehorende cloudaquarium, licht waaronder de foto's genomen zijn, weergaveniveau, duisternis van het water 's nachts |
| **Views** | De afbeeldingen; per water: omtrek, zandlijn (voor en achter), stenen met hun diepte, klikbare zones, getekende achtergrond en zijn texturen |
| **Devices** | Uw apparaten en entiteiten per verdieping en ruimte, naar de afbeelding gesleept |
| **Light & flow** | De lampen die elk water verlichten en hun positie; de pompen die het water bewegen |
| **Livestock** | Vissen (soort, aantal, grootte, thuis) en koralen (soort, grootte, kleuren, positie) |
| **Feeding** | De entiteiten die een voedering vastleggen, en waar het voer valt |
| **Monitoring** | De entiteiten voor pH, ORP, CO2 in de ruimte en KH-tests, wat een kalibratie aangeeft, de alarmdrempels en de status van de bewaking |

## Weergaveniveaus

Elk aquarium wordt op een van drie niveaus weergegeven; een kaart kan het verlagen, bijvoorbeeld op een trage wandtablet:

| Niveau | Toont |
|---|---|
| **Static** (`static`) | picture, devices and entities |
| **Light** (`light`) | plus the colour of the lamps |
| **Full** (`full`) | plus fish and corals |

Een foto van de technische ruimte met live apparaten erop is een prima `static`-aquarium.

## Waterbewaking

ReefTank vergelijkt uw aquarium met zijn eigen recente geschiedenis in plaats van met algemene grenzen, en geeft alarmen wanneer het afwijkt. pH en ORP kunnen van elke numerieke entiteit komen; een CO2-sensor in de ruimte is optioneel. De pH meet de KH niet: deze alarmen vertellen wanneer u moet testen.

| Alarm | Gaat af wanneer |
|---|---|
| **pH onder het gebruikelijke niveau** | Het 24-uursgemiddelde ligt 0,1 onder de mediaan van de laatste 14 dagen. Met een CO2-sensor geeft `cause` aan of de CO2 in de ruimte dit verklaart |
| **pH-schommeling groter dan gebruikelijk** | De 24-uursamplitude is 50 % groter dan gebruikelijk |
| **pH-dagpatroon verstoord** | De laatste 4 uur wijken af van de gebruikelijke vorm van de dag |
| **ORP onder het gebruikelijke niveau** | De ORP zonder pH-effect blijft 12 uur lang 30 mV onder de mediaan |
| **Verdachte sonde** | Een waarde 12 uur bevroren, 2 uur geen waarde, herhaalde pieken, een sprong, of pH en ORP die 2 dagen niet meer samen bewegen |
| **KH verandert te snel** | Twee opeenvolgende KH-tests verschillen meer dan 0,5 dKH |

De alarmen blijven de eerste 14 dagen onbekend, terwijl het aquarium wordt geleerd; alleen de verdachte sonde werkt vanaf het begin. Alle drempels zijn instelbaar.

Kies de entiteiten eenmalig. Deze dienst stelt ook de drempels in:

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

Met een KH-testentiteit (bijvoorbeeld de laatste meting van een ReefDose-kop) onderscheidt een recente test een echte KH-daling van een CO2-effect of een sondeprobleem (`cause`) en geeft met de CO2 een geschatte KH tussen twee tests.

Met een kalibratie-entiteit (de datum van de laatste afstelling van de sonde) vraagt een kalibratie geen actie: de metingen eromheen vervallen en de geschiedenis volgt na 24 uur het nieuwe niveau. Zet bij schoonmaken of waterverversing de pauzeschakelaar aan: die gaat na 6 uur vanzelf uit.

## Entiteiten

Elk aquarium is een apparaat met:

| Entiteit | Status |
|---|---|
| `sensor.<aquarium>_fish` | Aantal vissen, per soort in de attributen |
| `sensor.<aquarium>_corals` | Aantal koralen, per soort in de attributen |
| `event.<aquarium>_feeding` | Laatste voedering, met soort (automaat, snelkoppeling, handmatig) en bron |
| `sensor.<aquarium>_feedings_today` | Voederingen sinds middernacht |
| `sensor.<aquarium>_water_monitoring` | Status van de bewaking, leervoortgang in de attributen |
| `sensor.<aquarium>_ph_24_h_mean`, `sensor.<aquarium>_ph_swing_24_h` | 24-uursgemiddelde en -amplitude van de pH |
| `sensor.<aquarium>_orp_without_the_ph_effect` | ORP zonder het dagelijkse pH-effect |
| `sensor.<aquarium>_kh_estimated` | Geschatte KH tussen twee tests (vereist een test en de CO2) |
| `binary_sensor.<aquarium>_*` | De zes alarmen hierboven |
| `switch.<aquarium>_pause_monitoring` | Stopt de analyse tijdelijk |
| `sensor.<aquarium>_water_volume` | Netto watervolume (L), gelezen door de ReefDose-doseerregeling van de redsea-integratie |
| `sensor.<aquarium>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_no2`, `_no3`, `_po4`, `_nh3`, `_nh4`, `_o2`, `_salinity` | Laatste watertest van de parameter (KH, Ca, Mg, K, Sr, I, Fe, NO2, NO3, PO4, NH3, NH4, O2, saliniteit), met datum en recente resultaten in de attributen; gelezen door de ReefDose-doseerregeling van de redsea-integratie |

En het apparaat *ReefTank catalog*:

| Entiteit | Status |
|---|---|
| `update.reeftank_catalog` | Geïnstalleerde en nieuwste catalogusversie |
| `button.reeftank_catalog_check_for_updates` | Controleert meteen of er een nieuwe versie is |

## Chihiros-doseerpompen

De Chihiros-doseerpompen van de ene of de andere [chihiros](https://github.com/TheMicDiet/chihiros-led-control)-integratie (die van TheMicDiet) of [die van SH1FT-W](https://github.com/SH1FT-W/chihiros) (Bluetooth) worden aangestuurd zonder haar te wijzigen. ReefTank voegt aan het apparaat van de pomp toe wat ha-reef-card en de ReefTech-doseerpompen nodig hebben:

- `doser_heads`: de entiteiten van de pomp, kop per kop, onder dezelfde sleutels welke integratie ook (zonder kan de kaart de koppen niet onderscheiden)
- per kop zijn **supplement** (`doser_supplement`), gekozen in de supplementencatalogus; kiezen zet de reservoirgrootte van de integratie op de grootste verkochte maat, en, zolang de geassisteerde dosering van de kop uit staat, de parameter die het verhoogt (met de sterkte als het etiket die vermeldt)
- per kop zijn **programma** (`doser_schedule`) in de vorm van een ReefDose-schema (enkel, 24 uur, timer, aangepast, de dagen), verzonden met de dienst `doser_schedule`: via de schema-editor van de integratie van TheMicDiet, of `set_dosing_program` van die van SH1FT-W.
  Een pomp kan haar programma niet doorgeven: een programma dat in de Chihiros-app is ingesteld, is niet bekend. ReefTank meldt dan `external` in plaats van het concept van de editor te tonen, en leidt na een hele dag uit de teller van de pomp af hoe dat programma eruitziet (attribuut `observed`: volume, tijden tot op ongeveer 5 minuten, alleen de dagen waarop een dosis is gezien). Een schatting: een handmatige dosis uit de app telt mee. Een programma opslaan vanuit Home Assistant vervangt dat van de app
- per kop zijn **dagdosis** (`doser_daily_dose`): die van zijn programma, of de geschatte (tot dan onbekend)
- per kop de **geassisteerde dosering** van de ReefDose: de tests van het aquarium waarop de pomp staat (of van het enige aquarium), de volumes die de pomp als gedoseerd meldt; een dosis wordt op het programma van de kop toegepast en aangeboden aan `water_test` / `dose_advice` / `dose_apply`. De entiteiten ervan zijn verborgen zolang ze uit staat, behalve de modus
- per kop twee onderhoudstaken: kalibratie (elke 4 weken, vanzelf gedaan als de pomp een kalibratie meldt) en slang vervangen (elke 6 maanden)
- de **watertests**, **parameters** en **supplementen** van de [ReefTech-catalogus](https://github.com/Elwinmage/reeftech-catalog), gedownload en bijgehouden zodra een pomp wordt aangestuurd (apparaat *ReefTank dosing catalog*: een update-entiteit per sectie, automatische updates, *Nu bijwerken*); vóór de eerste download en offline dient de met ReefTank meegeleverde versie

## Diensten

| Dienst | Effect |
|---|---|
| `reeftank.feed` | Legt een voedering vast (automaten die Home Assistant niet kent, scripts) |
| `reeftank.livestock_add` | Voegt dieren toe aan de inventaris |
| `reeftank.livestock_remove` | Verwijdert dieren (verlies, weggegeven) |
| `reeftank.monitoring_configure` | Kiest de bewaakte entiteiten en de drempels |
| `reeftank.monitoring_reset` | Vergeet de geschiedenis om opnieuw te leren (nieuwe sonde) |
| `reeftank.water_test` | Legt het resultaat van een watertest vast (parameter, waarde, datum als het niet nu is) |
| `reeftank.water_test_update` | Corrigeert de waarde en/of de datum van een vastgelegd resultaat (`at` zoals de chemiesensor het toont) |
| `reeftank.water_test_delete` | Verwijdert een vastgelegd resultaat (mislukte test) |
| `reeftank.dose_advice` | Geeft de laatste test van een chemie met de trend en de dosis die elke doseerpomp in geassisteerde modus voorstelt; `water_test` antwoordt hetzelfde wanneer een antwoord wordt gevraagd |
| `reeftank.dose_apply` | Stuurt een voorgestelde dosis naar de doseerpomp (`advice`: de id die bij het voorstel is teruggegeven) |
| `reeftank.doser_schedule` | Stuurt een programma naar een kop van een Chihiros-doseerpomp (`device_id`, `head`, `schedule` in ReefDose-vorm) |

`aquarium` is de naam, het id of het apparaat-id van het aquarium.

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

## Soortencatalogus

Vissen, koralen en texturen komen uit de [ReefTank-catalogus](https://github.com/Elwinmage/reeftank-catalog), gedownload bij de eerste start (github.com moet één keer bereikbaar zijn) en daarna bijgehouden:

- een nieuwe versie wordt automatisch geïnstalleerd; *Instellingen → Apparaten & diensten → ReefTank → Configureren* zet dit uit;
- `button.reeftank_catalog_check_for_updates` controleert meteen in plaats van te wachten op de volgende controle (elke 12 uur);
- alleen wat gewijzigd is wordt gedownload, en een onderbroken update laat de vorige catalogus staan.

Uw eigen soorten horen in `<config>/reeftank/catalog/` (zelfde indeling als de catalogus): ze verschijnen in de editor zonder herstart.

## In House View

[House View](https://github.com/Elwinmage/ha-house-view-component) tekent uw woning in 3D op het dashboard: uw plattegrond op zijn terrein, de lampen, het weer, de seizoenen. Met ReefTank geïnstalleerd krijgen uw aquaria er hun plek in:

- **Een zone op maat van de bak**: in de editor van House View plaatst *Klikbare zones* → *Een aquarium toevoegen* een rechthoek op een muur (de voorkant van de bak) of op een vloer (de bovenkant), met de afmetingen van het tabblad **Aquarium**
- **Live op zijn plek**: de zone toont de aquariumkaart, met bewegende vissen, in de weergave van uw keuze (anders de standaardweergave)
- **Een tik** op de zone opent de aquariumweergave in een venster, met haar apparaten en entiteiten
- **Alarmen**: de alarmen van de waterbewaking verschijnen in de alarmbadge van House View, zonder iets in te stellen

Aan de kant van ReefTank valt niets in te stellen: House View vindt de aquaria vanzelf. De aquariumkaart van [ha-reef-card](https://github.com/Elwinmage/ha-reef-card) moet geïnstalleerd zijn.

House View in actie:

[![Bekijk de video](https://img.youtube.com/vi/MyXz5AVbtJI/0.jpg)](https://www.youtube.com/watch?v=MyXz5AVbtJI)

## Technische referentie

Datamodel, WebSocket-API, weergaveketen, visgedrag, spriteformaat en catalogusupdates: [technische referentie](../../doc/en/technical.md) (in het Engels).

## Ontwikkeling

De tests dekken de integratie volledig af en de CI bewaakt dat. `scripts/gen_readme.py` genereert deze pagina en haar zeven vertalingen: pas dat script aan, niet de gegenereerde bestanden.

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python3 scripts/check_translation.py
python3 scripts/gen_readme.py
```
