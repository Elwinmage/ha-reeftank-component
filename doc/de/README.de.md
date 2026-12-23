# ReefTank 🐟
> Teil des [**ReefTech-Projekt-Ökosystems**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/de/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech ist der Aquarium-Bereich von [**ElwinTech**](https://elwinmage.github.io/elwintech/de/) — das ganze Haus in Home Assistant, mit seiner animierten 3D-Ansicht.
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

# Unterstützte Sprachen: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/fr/README.fr.md) <img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/es/README.es.md) [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pt/README.pt.md)

Home-Assistant-Integration hinter der **Aquariumkarte** von [ha-reef-card](https://github.com/Elwinmage/ha-reef-card): ein lebendiges Bild Ihres Beckens, beleuchtet von Ihren echten Lampen, bevölkert von animierten Fischen und Korallen, mit Ihren Geräten und Entitäten darauf.

Sie speichert die Aquarien, ihre Bilder und ihren Besatz, protokolliert die Fütterungen und hält den Artenkatalog aktuell. Nichts Herstellerspezifisches: sie funktioniert mit Red Sea, Aqua Medic oder jedem anderen Gerät, das Home Assistant kennt.

<p align="center">
  <img src="../../doc/img/preview.webp" width="80%" alt="Die Aquariumkarte"/>
</p>

Die Aquariumkarte in Aktion:

[![Video ansehen](https://img.youtube.com/vi/ZtYobmQZf9k/0.jpg)](https://www.youtube.com/watch?v=ZtYobmQZf9k)

<!-- ecosystem:start -->

## Verwandte Projekte

Die ReefTech-Projekte greifen ineinander: die Integrationen bringen Ihre Geräte in Home Assistant, die Karte zeigt und steuert sie, und das Backup hält sie bei einem Stromausfall am Laufen. Jedes funktioniert auch für sich allein.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Projekt</th>
    <th>Funktion</th>
    <th>Arbeitet mit</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Red Sea ReefBeat-Geräte, lokal gesteuert ohne Cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun und ReefWave.<br />Alarm-Blueprint für abweichende Modi, Kalibrierungen und niedrigen Akkustand. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Aqua Medic-Pumpen über die Gizwits-Cloud-API: EcoDrift- und SmartDrift-Strömungspumpen, DC Runner Rückförder- und Abschäumerpumpen, Reefdoser EVO 1, EVO 3 und EVO 5 Dosierpumpen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>VSON-Futterautomaten über die VSON-Cloud-API: der WP8621 (Füttern, Akku, Warnung bei wenig Futter) und generische Erkennung jedes anderen VSON-Geräts. Der WP8621 kann auch vollständig lokal mit ESPHome laufen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Reinigungs- und Verschleißverfolgung für Geräte, die Home Assistant nicht erreicht: Strömungspumpen, Rückförderpumpen, Abschäumer, Reaktoren, alles was von Hand gewartet wird.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Interaktive grafische Ansicht jedes Geräts auf Ihrem Dashboard und der einzige Weg, erweiterte Zeitpläne zu bearbeiten. Liest die vier Integrationen über den gemeinsamen <code>reef_role</code>-Vertrag, ohne Konfiguration auf Kartenseite. Zeichnet außerdem die Energieflüsse von reefbeatEnergyBackup. Ihre Aquariumkarte erweckt Ihr Becken mit ha-reeftank-component zum Leben.</td>
    <td>alle vier Integrationen und ha-reeftank-component für das Aquarium</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><b>ha-reeftank-component</b><br /><i>(dieses Repository)</i></td>
    <td>Ein lebendiges Bild Ihres Beckens auf dem Dashboard: Ihr Foto, beleuchtet von Ihren echten Lampen, mit animierten Fischen und Korallen und Ihren Geräten und Entitäten darauf. Speichert die Aquarien und ihren Besatz, protokolliert die Fütterungen.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Fische, Korallen und Texturen der Aquariumkarte, von ha-reeftank-component heruntergeladen und aktuell gehalten.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In Entwicklung.</b> Eine 3D-gedruckte Kammer und eine ESP32-S3-Kamera, die kolorimetrische Wassertests (Nitrat, Nitrit, Iod…) anstelle des Auges lesen, allein oder aus Home Assistant. Die Werte werden in ha-reeftank-component gespeichert, mit ihrer Tendenz und der Dosis, die eine ReefDose, ein Reefdoser EVO oder eine Chihiros-Pumpe in assistierter Dosierung daraus vorschlägt, angewendet nach Ihrem Ja.</td>
    <td>ha-reeftank-component, und ha-reefbeat-component oder ha-aquamedic-component für die assistierte Dosierung (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><a href="https://github.com/Elwinmage/reef-co2-scrubber"><b>reef-co2-scrubber</b></a></td>
    <td>🚧 <b>In Entwicklung.</b> Ein 3D-gedruckter CO₂-Abscheider im Umluftbetrieb (Atemkalk): Die Luft aus dem Abschäumertopf läuft wieder durch den Atemkalk, statt in den Raum zu entweichen. Mit Wasserabscheider und Überwachung in Home Assistant: Verbrauch des Atemkalks per Kamera, Luftstrom und Füllstand des Abscheiders, eigene Lovelace-Karte und ein Blueprint für die drei Warnungen.</td>
    <td>eigenständig: Lovelace-Karte und Blueprint sind dabei</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Automatisierungs-Blueprints für das gesamte Ökosystem: überfällige Wartungen, über den <code>reef_role</code>-Vertrag gefunden, nicht mehr erreichbare Geräte, ein regelmäßiger Heizertest und eine Relaisüberwachung. Acht Sprachen.</td>
    <td>alle vier Integrationen</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Batterie-Backup bei Stromausfall. Ein 24V LiFePO₄-Pack, gesteuert von einem Raspberry Pi, mit schrittweiser Reduzierung der Pumpendrehzahl je nach Ladezustand.</td>
    <td>eigenständig oder zusammen mit ha-reefbeat-component und ha-reef-card</td>
  </tr>
</table>

Alle zusammen sind auf der [ReefTech-Projektseite](https://elwinmage.github.io/reeftank/) dokumentiert.

<!-- ecosystem:end -->

## Funktionen

- **Ihr Foto, lebendig**: Wasser auf einem Foto Ihres Beckens umranden, die Karte animiert es
- **Echtes Licht**: das Wasser nimmt Farbe und Intensität Ihrer Lampen an (ReefLED oder jede `light`), nachts abgedunkelt, aber gut erkennbar
- **Fische und Korallen** aus dem [ReefTank-Katalog](https://github.com/Elwinmage/reeftank-catalog): Schwärme, Freiwasserschwimmer, Bodenbewohner, Grundeln, die aus ihrer Höhle schauen, Korallen, die sich mit den Pumpen wiegen
- **Tiefe**: Fische schwimmen hinter den umrandeten Steinen und ruhen nachts auf dem Sand
- **Gezeichnetes Becken**: kein schönes Foto vom Wasser? Zeichnen Sie es (Wasser, Sand, Gesteinstexturen) und behalten Sie den Rest des Fotos
- **Geräte und Entitäten** als Miniaturen auf dem Bild abgelegt oder darauf umrandet, anklickbar; Zonen, die ein anderes Bild öffnen (das Technikbecken im Schrank)
- **Fütterung**: Futterautomaten, Red-Sea-Kurzbefehle oder ein Dienst protokollieren jede Fütterung; die Fische eilen zur Futterstelle
- **Bestand**: Anzahl der Fische und Korallen als Sensoren, mit Verlauf
- **Meer-, Süß- oder Brackwasser**: Wählen Sie das Wasser des Beckens, der Editor bietet nur die Arten an, die darin leben
- **Wassertests**: KH, Ca, Mg, NO3, PO4… über die Karte, einen Dienst oder [reef-colorimeter](https://github.com/Elwinmage/reef-colorimeter) erfasst, das die Küvette anstelle des Auges abliest, pro Parameter als Sensoren mit Verlauf aufbewahrt
- **In Ihrem Haus**: Mit [House View](https://github.com/Elwinmage/ha-house-view-component) erscheint das Aquarium live an seinem Platz in der 3D-Ansicht Ihres Zuhauses

## Installation

### Direkte Installation

Klicken Sie hier, um das Repository direkt im Marketplace zu öffnen, und klicken Sie auf „Installieren“: [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Elwinmage&repository=ha-reeftank-component&category=integration)

### Suche im Marketplace

Oder suchen Sie in *Einstellungen > Marketplace* nach „ReefTank“. Bei einem Home Assistant vor 2026.11 funktionieren dieselben Schritte in HACS.

Fügen Sie dann die Integration hinzu (ein Eintrag, nichts zu konfigurieren; mit HACS auf einem älteren Home Assistant zuerst neu starten): [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=reeftank)

Die Aquariumkarte selbst kommt mit [ha-reef-card](https://github.com/Elwinmage/ha-reef-card), ebenfalls zu installieren.

## Erste Schritte

1. Fügen Sie einem Dashboard eine **Reef Aquarium Card** hinzu (`custom:reef-aquarium-card`).
2. Legen Sie in ihrem Editor ein Aquarium an (**Neues Aquarium**), dann **Szene bearbeiten**.
3. **Ansichten**: ein Foto Ihres Beckens hochladen, das Wasser umranden, Sandlinie und Steine nachzeichnen.
4. **Geräte** und **Licht & Strömung**: Geräte und Entitäten auf das Bild ziehen, Lampen platzieren.
5. **Besatz**: Fische und Korallen hinzufügen, dann speichern.

Vom Foto zum lebendigen Becken, jeweils in etwa zwei Minuten: Wasser und Steine umranden, Besatz und Geräte hinzufügen, den Lampen folgen, dann das Becken in House View. Ein Süßwasserbecken:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-freshwater.webp" width="800" alt="Ein Süßwasserbecken, aus einem Foto erstellt"/>

… und ein Riffbecken mit 2000 L:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-reef.webp" width="800" alt="Ein Riffbecken mit 2000 L, aus einem Foto erstellt"/>

Die Kartenkonfiguration enthält nur die Aquarium-ID; alles andere speichert die Integration:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2        # set by the card editor
view: front           # optional
render: static        # optional: static, light or full
```

## Der Szeneneditor

Ein Vollbilddialog, aus dem Karteneditor geöffnet, mit sieben Reitern:

| Reiter | Was man dort macht |
|---|---|
| **Aquarium** | Name, Wasser (Meer-, Süß- oder Brackwasser), Maße, das passende Cloud-Aquarium, Licht, unter dem die Fotos entstanden, Darstellungsstufe, Dunkelheit des Wassers nachts |
| **Ansichten** | Bilder; für jedes Wasser: Umriss, Sandlinie (vorne und hinten), Steine mit ihrer Tiefe, anklickbare Zonen, gezeichneter Hintergrund und seine Texturen |
| **Geräte** | Ihre Geräte und Entitäten nach Etage und Bereich, auf das Bild gezogen |
| **Licht & Strömung** | Lampen, die jedes Wasser beleuchten, und ihre Position; Pumpen, die das Wasser bewegen |
| **Besatz** | Fische (Art, Anzahl, Größe, Revier) und Korallen (Art, Größe, Farben, Position) |
| **Fütterung** | Entitäten, die eine Fütterung protokollieren, und wo das Futter fällt |
| **Überwachung** | Die Entitäten für pH, ORP, CO2 im Raum und KH-Tests, was eine Kalibrierung anzeigt, die Alarmschwellen und der Status der Überwachung |

## Darstellungsstufen

Jedes Aquarium wird in einer von drei Stufen dargestellt; eine Karte kann sie senken, z. B. auf einem langsamen Wandtablet:

| Stufe | Zeigt |
|---|---|
| **Statisch** (`static`) | Bild, Geräte und Entitäten |
| **Licht** (`light`) | plus die Farbe der Lampen |
| **Voll** (`full`) | plus Fische und Korallen |

Ein Foto des Technikraums mit live angezeigten Geräten ist ein vollwertiges `static`-Aquarium.

## Wasserüberwachung

ReefTank vergleicht Ihr Becken mit seinem eigenen jüngsten Verlauf statt mit allgemeinen Grenzwerten und löst Alarme aus, wenn es davon abweicht. pH und ORP können von jeder numerischen Entität stammen; ein CO2-Sensor im Raum ist optional. Der pH misst nicht die KH: Diese Alarme sagen Ihnen, wann ein Test fällig ist.

| Alarm | Löst aus, wenn |
|---|---|
| **pH unter dem üblichen Niveau** | Das 24-h-Mittel liegt 0,1 unter dem Median der letzten 14 Tage. Mit CO2-Sensor zeigt `cause`, ob das CO2 im Raum dies erklärt |
| **pH-Schwankung größer als üblich** | Die 24-h-Amplitude übersteigt die übliche um 50 % |
| **pH-Tagesverlauf gestört** | Die letzten 4 Stunden weichen von der üblichen Tagesform ab |
| **ORP unter dem üblichen Niveau** | Der ORP ohne pH-Effekt bleibt 12 Stunden lang 30 mV unter seinem Median |
| **Verdächtige Sonde** | 12 Stunden eingefrorener Wert, 2 Stunden kein Wert, wiederholte Spitzen, ein Sprung, oder pH und ORP bewegen sich 2 Tage nicht mehr gemeinsam |
| **KH ändert sich zu schnell** | Zwei aufeinanderfolgende KH-Tests weichen um mehr als 0,5 dKH ab |

Die Alarme bleiben in den ersten 14 Tagen unbekannt, während das Becken gelernt wird; nur die verdächtige Sonde funktioniert von Anfang an. Alle Schwellen sind einstellbar.

Wählen Sie die Entitäten einmalig. Dieser Dienst setzt auch die Schwellen:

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

Mit einer KH-Test-Entität (z. B. der letzten Messung eines ReefDose-Kopfes) unterscheidet ein aktueller Test einen echten KH-Rückgang von einem CO2-Effekt oder einem Sondenproblem (`cause`) und liefert mit dem CO2 eine geschätzte KH zwischen zwei Tests.

Mit einer Kalibrierentität (dem letzten Justierdatum der Sonde) ist bei einer Kalibrierung nichts zu tun: Die Messwerte darum herum werden verworfen, und der Verlauf folgt nach 24 Stunden dem neuen Niveau. Schalten Sie für eine Reinigung oder einen Wasserwechsel den Pausenschalter ein: Er schaltet sich nach 6 Stunden selbst aus.

## Entitäten

Jedes Aquarium ist ein Gerät mit:

| Entität | Zustand |
|---|---|
| `sensor.<aquarium>_fish` | Anzahl der Fische, pro Art in den Attributen |
| `sensor.<aquarium>_corals` | Anzahl der Korallen, pro Art in den Attributen |
| `event.<aquarium>_feeding` | Letzte Fütterung, mit Art (Futterautomat, Kurzbefehl, manuell) und Quelle |
| `sensor.<aquarium>_feedings_today` | Fütterungen seit Mitternacht |
| `sensor.<aquarium>_water_monitoring` | Status der Überwachung, Lernfortschritt in den Attributen |
| `sensor.<aquarium>_ph_24_h_mean`, `sensor.<aquarium>_ph_swing_24_h` | 24-h-Mittel und -Amplitude des pH |
| `sensor.<aquarium>_orp_without_the_ph_effect` | ORP ohne den täglichen pH-Effekt |
| `sensor.<aquarium>_kh_estimated` | Geschätzte KH zwischen zwei Tests (braucht einen Test und das CO2) |
| `binary_sensor.<aquarium>_*` | Die sechs Alarme oben |
| `switch.<aquarium>_pause_monitoring` | Setzt die Analyse aus |
| `sensor.<aquarium>_water_volume` | Netto-Wasservolumen (L), von der ReefDose-Dosierregelung der redsea-Integration gelesen |
| `sensor.<aquarium>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_no2`, `_no3`, `_po4`, `_nh3`, `_nh4`, `_o2`, `_salinity` | Letzter Wassertest des Parameters (KH, Ca, Mg, K, Sr, I, Fe, NO2, NO3, PO4, NH3, NH4, O2, Salinität), Datum und jüngste Ergebnisse in den Attributen; von der ReefDose-Dosierregelung der redsea-Integration gelesen |

Und das Gerät *ReefTank catalog*:

| Entität | Zustand |
|---|---|
| `update.reeftank_catalog` | Installierte und neueste Katalogversion |
| `button.reeftank_catalog_check_for_updates` | Prüft sofort, ob eine neue Version vorliegt |

## Chihiros-Dosierpumpen

Die Chihiros-Dosierpumpen der einen oder anderen [chihiros](https://github.com/TheMicDiet/chihiros-led-control)-Integration (von TheMicDiet) oder [der von SH1FT-W](https://github.com/SH1FT-W/chihiros) (Bluetooth) werden gesteuert, ohne sie zu ändern. ReefTank ergänzt am Gerät der Pumpe, was ha-reef-card und die ReefTech-Dosierer brauchen:

- `doser_heads`: die Entitäten der Pumpe, Kopf für Kopf, unter denselben Schlüsseln, welche Integration auch immer (ohne sie kann die Karte die Köpfe nicht unterscheiden)
- je Kopf sein **Zusatz** (`doser_supplement`), im Zusatz-Katalog gewählt; die Wahl setzt die Behältergröße der Integration auf die größte Verkaufsgröße, und, solange die assistierte Dosierung des Kopfes aus ist, den Parameter, den er anhebt (mit seiner Wirkstärke, wenn das Etikett sie angibt)
- je Kopf sein **Programm** (`doser_schedule`) in der Form eines ReefDose-Zeitplans (einmalig, 24 Stunden, Timer, benutzerdefiniert, die Tage), gesendet mit dem Dienst `doser_schedule`: über den Zeitplan-Editor der Integration von TheMicDiet oder `set_dosing_program` der von SH1FT-W.
  Eine Pumpe kann ihr Programm nicht mitteilen: Ein in der Chihiros-App eingestelltes Programm ist nicht bekannt. ReefTank meldet dann `external`, statt den Entwurf des Editors zu zeigen, und leitet nach einem ganzen Tag aus dem Zähler der Pumpe ab, wie dieses Programm aussieht (Attribut `observed`: Menge, Zeiten auf etwa 5 Minuten genau, nur die Tage, an denen eine Dosis gesehen wurde). Eine Schätzung: Eine manuelle Dosis aus der App zählt mit. Ein aus Home Assistant gespeichertes Programm ersetzt das der App
- je Kopf seine **Tagesdosis** (`doser_daily_dose`): die seines Programms oder die geschätzte (bis dahin unbekannt)
- je Kopf die **assistierte Dosierung** der ReefDose: die Tests des Aquariums, auf dem die Pumpe platziert ist (oder des einzigen Aquariums), die von der Pumpe gemeldeten Dosiermengen; eine Dosis wird auf das Programm des Kopfes angewendet und `water_test` / `dose_advice` / `dose_apply` angeboten. Ihre Entitäten sind ausgeblendet, solange sie aus ist, bis auf den Modus
- je Kopf zwei Wartungsaufgaben: Kalibrierung (alle 4 Wochen, von selbst erledigt, wenn die Pumpe eine Kalibrierung meldet) und Schlauchwechsel (alle 6 Monate)
- die **Wassertests**, **Parameter** und **Zusätze** des [ReefTech-Katalogs](https://github.com/Elwinmage/reeftech-catalog), heruntergeladen und aktuell gehalten, sobald eine Pumpe gesteuert wird (Gerät *ReefTank dosing catalog*: eine Update-Entität je Abschnitt, automatische Updates, *Jetzt aktualisieren*); vor dem ersten Download und offline dient der mit ReefTank gelieferte Stand

## Dienste

| Dienst | Wirkung |
|---|---|
| `reeftank.feed` | Protokolliert eine Fütterung (Futterautomaten außerhalb von Home Assistant, Skripte) |
| `reeftank.livestock_add` | Fügt dem Bestand Tiere hinzu |
| `reeftank.livestock_remove` | Entfernt Tiere (Verluste, Abgabe) |
| `reeftank.monitoring_configure` | Wählt die überwachten Entitäten und die Schwellen |
| `reeftank.monitoring_reset` | Verwirft den Verlauf, um neu zu lernen (neue Sonde) |
| `reeftank.water_test` | Erfasst das Ergebnis eines Wassertests (Parameter, Wert, Datum, falls nicht jetzt) |
| `reeftank.water_test_update` | Korrigiert Wert und/oder Datum eines gespeicherten Ergebnisses (`at` wie vom Chemie-Sensor aufgeführt) |
| `reeftank.water_test_delete` | Entfernt ein gespeichertes Ergebnis (fehlerhafter Test) |
| `reeftank.dose_advice` | Liefert den letzten Test einer Chemie mit Trend und der Dosis, die jede Dosierpumpe im Assistenzmodus vorschlägt; `water_test` antwortet dasselbe, wenn eine Antwort angefordert wird |
| `reeftank.dose_apply` | Sendet eine vorgeschlagene Dosis an ihre Dosierpumpe (`advice`: die mit dem Vorschlag gelieferte ID) |
| `reeftank.doser_schedule` | Sendet ein Programm an einen Kopf einer Chihiros-Dosierpumpe (`device_id`, `head`, `schedule` in ReefDose-Form) |

`aquarium` ist Name, ID oder Geräte-ID des Aquariums.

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

## Artenkatalog

Fische, Korallen und Texturen stammen aus dem [ReefTank-Katalog](https://github.com/Elwinmage/reeftank-catalog), beim ersten Start heruntergeladen (github.com muss einmal erreichbar sein) und dann aktuell gehalten:

- eine neue Version wird automatisch installiert; *Einstellungen → Geräte & Dienste → ReefTank → Konfigurieren* schaltet das ab;
- `button.reeftank_catalog_check_for_updates` prüft sofort, statt auf die nächste Prüfung (alle 12 Stunden) zu warten;
- nur Geändertes wird heruntergeladen, und ein abgebrochenes Update lässt den bisherigen Katalog unangetastet.

Eigene Arten gehören nach `<config>/reeftank/catalog/` (gleicher Aufbau wie der Katalog): sie erscheinen ohne Neustart im Editor.

## In House View

[House View](https://github.com/Elwinmage/ha-house-view-component) zeichnet Ihr Zuhause in 3D auf dem Dashboard: Ihren Plan auf seinem Gelände, Lichter, Wetter, Jahreszeiten. Mit installiertem ReefTank nehmen Ihre Aquarien darin ihren Platz ein:

- **Eine Zone in der Größe des Beckens**: Im Editor von House View legt *Antippbare Zonen* → *Aquarium hinzufügen* ein Rechteck auf eine Wand (die Front des Beckens) oder einen Boden (seine Oberseite), in der Größe der Maße des Tabs **Aquarium**
- **Live an seinem Platz**: Die Zone zeigt die Aquariumkarte mit bewegten Fischen, in der Ansicht Ihrer Wahl (sonst in der Standardansicht)
- **Ein Tippen** auf die Zone öffnet die Aquarienansicht in einem Fenster, mit ihren Geräten und Entitäten
- **Alarme**: Die Alarme der Wasserüberwachung erscheinen im Alarm-Badge von House View, ohne etwas einzustellen

Auf der ReefTank-Seite ist nichts einzustellen: House View findet die Aquarien selbst. Die Aquariumkarte von [ha-reef-card](https://github.com/Elwinmage/ha-reef-card) muss installiert sein.

House View in Aktion:

[![Video ansehen](https://img.youtube.com/vi/MyXz5AVbtJI/0.jpg)](https://www.youtube.com/watch?v=MyXz5AVbtJI)

## Technische Referenz

Datenmodell, WebSocket-API, Render-Pipeline, Fischverhalten, Sprite-Format und Katalog-Updates: [technische Referenz](../../doc/en/technical.md) (auf Englisch).

## Entwicklung

Die Tests decken die Integration vollständig ab, und die CI sorgt dafür, dass es so bleibt. `scripts/gen_readme.py` erzeugt diese Seite und ihre sieben Übersetzungen: dort ändern, nicht in den erzeugten Dateien.

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python3 scripts/check_translation.py
python3 scripts/gen_readme.py
```
