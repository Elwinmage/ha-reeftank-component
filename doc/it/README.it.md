# ReefTank 🐟
> Parte dell'[**ecosistema di progetti ReefTech**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/it/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech è il polo acquario di [**ElwinTech**](https://elwinmage.github.io/elwintech/it/) — tutta la casa in Home Assistant, con la sua vista 3D animata.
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

# Lingue disponibili: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/de/README.de.md) [<img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/es/README.es.md) <img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pt/README.pt.md)

Integrazione Home Assistant dietro la **scheda acquario** di [ha-reef-card](https://github.com/Elwinmage/ha-reef-card): un'immagine viva della vostra vasca, illuminata dalle vostre vere lampade, popolata di pesci e coralli animati, con sopra i vostri dispositivi ed entità.

Conserva gli acquari, le loro immagini e la loro fauna, registra le alimentazioni e tiene aggiornato il catalogo delle specie. Niente di legato a una marca: funziona con Red Sea, Aqua Medic o qualsiasi altra apparecchiatura nota a Home Assistant.

<p align="center">
  <img src="../../doc/img/preview.webp" width="80%" alt="La scheda acquario"/>
</p>

La scheda acquario in azione:

[![Guarda il video](https://img.youtube.com/vi/ZtYobmQZf9k/0.jpg)](https://www.youtube.com/watch?v=ZtYobmQZf9k)

<!-- ecosystem:start -->

## Progetti correlati

I progetti ReefTech si incastrano tra loro: le integrazioni portano la tua attrezzatura in Home Assistant, la scheda la mostra e la pilota, e il backup la mantiene in funzione durante un blackout. Ognuno funziona anche da solo.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Progetto</th>
    <th>Ruolo</th>
    <th>Funziona con</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Dispositivi Red Sea ReefBeat, pilotati in locale senza cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun e ReefWave.<br />blueprint di allerta per modalità anomale, calibrazioni e batteria scarica. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Pompe Aqua Medic tramite l'API cloud Gizwits: pompe di movimento EcoDrift e SmartDrift, pompe DC Runner di risalita e dello schiumatoio, pompe dosometriche Reefdoser EVO 1, EVO 3 ed EVO 5.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>Alimentatori automatici VSON tramite l'API cloud VSON: l'alimentatore WP8621 (alimenta, batteria, avviso cibo scarso) e rilevamento generico di qualsiasi altro dispositivo VSON. Il WP8621 può anche funzionare totalmente in locale con ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Tracciamento di pulizia e usura per l'attrezzatura che Home Assistant non può interrogare: pompe di movimento, pompe di risalita, schiumatoi, reattori, tutto ciò che curi a mano.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Vista grafica interattiva di ogni dispositivo sulla tua dashboard, e unico modo per modificare le programmazioni avanzate. Legge le quattro integrazioni tramite il contratto <code>reef_role</code> comune, senza configurazione lato scheda. Disegna anche i flussi di energia di reefbeatEnergyBackup. La sua scheda acquario dà vita alla vostra vasca con ha-reeftank-component.</td>
    <td>tutte e quattro le integrazioni, e ha-reeftank-component per l'acquario</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><b>ha-reeftank-component</b><br /><i>(questo repository)</i></td>
    <td>Un'immagine viva della vostra vasca sulla plancia: la vostra foto, illuminata dalle vostre vere lampade, con pesci e coralli animati, e sopra i vostri dispositivi ed entità. Conserva gli acquari e la loro fauna, registra le alimentazioni.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Pesci, coralli e texture della scheda acquario, scaricati e tenuti aggiornati da ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>In fase di sviluppo.</b> Una camera stampata in 3D e una fotocamera ESP32-S3 che leggono al posto dell'occhio i test colorimetrici dell'acqua (nitrato, nitrito, iodio…), da sole o da Home Assistant. Valori registrati in ha-reeftank-component, con la loro tendenza e la dose che una ReefDose, una Reefdoser EVO o una pompa Chihiros in dosaggio assistito ne ricava, applicata dopo il vostro sì.</td>
    <td>ha-reeftank-component, e ha-reefbeat-component o ha-aquamedic-component per il dosaggio assistito (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><a href="https://github.com/Elwinmage/reef-co2-scrubber"><b>reef-co2-scrubber</b></a></td>
    <td>🚧 <b>In fase di sviluppo.</b> Uno scrubber di CO₂ a ricircolo (calce sodata) stampato in 3D: l'aria del bicchiere dello schiumatoio ripassa nella calce sodata invece di uscire nella stanza. Con la sua trappola per l'acqua e il monitoraggio in Home Assistant: consumo della calce sodata visto da una fotocamera, flusso d'aria e livello della trappola, la sua scheda Lovelace e un blueprint per i tre avvisi.</td>
    <td>da solo: scheda Lovelace e blueprint sono inclusi</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Blueprint di automazione comuni a tutto l'ecosistema: manutenzioni scadute trovate tramite il contratto <code>reef_role</code>, dispositivi diventati irraggiungibili, un test periodico dei riscaldatori e una sorveglianza dei relè. Otto lingue.</td>
    <td>tutte e quattro le integrazioni</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Backup a batteria in caso di blackout. Un pacco 24V LiFePO₄ gestito da un Raspberry Pi, con degrado progressivo della velocità delle pompe in base allo stato di carica.</td>
    <td>da solo, o insieme a ha-reefbeat-component e ha-reef-card</td>
  </tr>
</table>

Sono tutti documentati insieme sulla [pagina del progetto ReefTech](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Funzionalità

- **La vostra foto, viva**: contornate l'acqua su una foto della vasca, la scheda la anima
- **Luce reale**: l'acqua prende colore e intensità delle vostre lampade (ReefLED o qualsiasi `light`), scurita di notte ma leggibile
- **Pesci e coralli** dal [catalogo ReefTank](https://github.com/Elwinmage/reeftank-catalog): banchi, nuotatori di acque libere, pesci di sabbia, ghiozzi che spuntano dalla tana, coralli che ondeggiano con le pompe
- **Profondità**: i pesci passano dietro le rocce contornate e di notte riposano sulla sabbia
- **Vasca disegnata**: nessuna bella foto dell'acqua? Disegnatela (acqua, sabbia, texture di roccia) tenendo il resto della foto
- **Dispositivi ed entità** posati sull'immagine come miniature, o contornati su di essa, cliccabili; zone che aprono un'altra immagine (la sump nel mobile)
- **Alimentazione**: alimentatori, scorciatoie Red Sea o un servizio registrano ogni alimentazione; i pesci accorrono al punto di alimentazione
- **Inventario**: numero di pesci e coralli come sensori, con la loro cronologia
- **Marino, d'acqua dolce o salmastra**: scegliete l'acqua della vasca, l'editor propone solo le specie che ci vivono
- **Test dell'acqua**: KH, Ca, Mg, NO3, PO4… inseriti dalla scheda, con un servizio o da [reef-colorimeter](https://github.com/Elwinmage/reef-colorimeter), che legge la provetta al posto dell'occhio, conservati per parametro come sensori con la loro cronologia
- **Nella vostra casa**: con [House View](https://github.com/Elwinmage/ha-house-view-component), l'acquario si mostra dal vivo al suo posto nella vista 3D della vostra abitazione

## Installazione

### Installazione diretta

Fate clic qui per aprire il repository direttamente nel Marketplace, poi su «Installa»: [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Elwinmage&repository=ha-reeftank-component&category=integration)

### Ricerca nel Marketplace

Oppure cercate «ReefTank» in *Impostazioni > Marketplace*. Su un Home Assistant precedente a 2026.11, gli stessi passaggi funzionano in HACS.

Aggiungete poi l'integrazione (una voce, niente da configurare; con HACS su un Home Assistant più vecchio, riavviate prima): [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=reeftank)

La scheda acquario arriva con [ha-reef-card](https://github.com/Elwinmage/ha-reef-card), da installare anch'essa.

## Primi passi

1. Aggiungete una **Reef Aquarium Card** a una plancia (`custom:reef-aquarium-card`).
2. Nel suo editor, create un acquario (**Nuovo acquario**), poi **Modifica la scena**.
3. **Viste**: caricate una foto della vasca, contornate l'acqua, tracciate la linea della sabbia e le rocce.
4. **Dispositivi** e **Luce e corrente**: posate dispositivi ed entità sull'immagine, posizionate le lampade.
5. **Fauna**: aggiungete pesci e coralli, poi salvate.

Dalla foto alla vasca viva, circa due minuti ciascuno: contornare l'acqua e le rocce, aggiungere fauna e dispositivi, seguire le lampade, poi la vasca in House View. Una vasca d'acqua dolce:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-freshwater.webp" width="800" alt="Una vasca d'acqua dolce creata da una foto"/>

… e una vasca di barriera da 2000 L:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-reef.webp" width="800" alt="Una vasca di barriera da 2000 L creata da una foto"/>

La configurazione della scheda contiene solo l'id dell'acquario; tutto il resto è conservato dall'integrazione:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2        # set by the card editor
view: front           # optional
render: static        # optional: static, light or full
```

## L'editor di scena

Una finestra a schermo intero, aperta dall'editor della scheda, con sette schede:

| Scheda | Cosa si fa |
|---|---|
| **Acquario** | Nome, acqua (marina, dolce o salmastra), dimensioni, l'acquario cloud corrispondente, luce con cui sono state scattate le foto, livello di resa, oscurità dell'acqua di notte |
| **Viste** | Le immagini; per ogni acqua: contorno, linea della sabbia (davanti e dietro), rocce e loro profondità, zone cliccabili, sfondo disegnato e sue texture |
| **Dispositivi** | I vostri dispositivi ed entità per piano e area, trascinati sull'immagine |
| **Luce e corrente** | Le lampade che illuminano ogni acqua e la loro posizione; le pompe che muovono l'acqua |
| **Fauna** | Pesci (specie, numero, taglia, rifugio) e coralli (specie, taglia, colori, posizione) |
| **Alimentazione** | Le entità che registrano un'alimentazione, e dove cade il cibo |
| **Monitoraggio** | Le entità di pH, ORP, CO2 della stanza e test KH, ciò che segnala una calibrazione, le soglie degli allarmi e lo stato del monitoraggio |

## Livelli di resa

Ogni acquario è reso a uno di tre livelli; una scheda può abbassarlo, ad esempio su un tablet a muro lento:

| Livello | Mostra |
|---|---|
| **Statico** (`static`) | immagine, dispositivi ed entità |
| **Luce** (`light`) | più il colore delle lampade |
| **Completo** (`full`) | più pesci e coralli |

Una foto del locale tecnico con i dispositivi in tempo reale è un ottimo acquario `static`.

## Monitoraggio dell'acqua

ReefTank confronta la vasca con il suo storico recente, invece che con limiti universali, e lancia allarmi quando si allontana dal solito. pH e ORP possono provenire da qualsiasi entità numerica; un sensore di CO2 nella stanza è facoltativo. Il pH non misura il KH: questi allarmi indicano quando fare un test.

| Allarme | Scatta quando |
|---|---|
| **pH sotto il livello abituale** | La media di 24 h è 0,1 sotto la mediana degli ultimi 14 giorni. Con un sensore di CO2, `cause` indica se la CO2 della stanza lo spiega |
| **Ampiezza del pH superiore al solito** | L'ampiezza di 24 h supera quella abituale del 50 % |
| **Profilo giornaliero del pH alterato** | Le ultime 4 ore si allontanano dalla forma abituale della giornata |
| **ORP sotto il livello abituale** | L'ORP, senza l'effetto del pH, resta 30 mV sotto la mediana per 12 ore |
| **Sonda sospetta** | Valore bloccato per 12 ore, nessun valore per 2 ore, picchi ripetuti, un salto, o pH e ORP che non si muovono più insieme per 2 giorni |
| **KH che varia troppo in fretta** | Due test KH consecutivi differiscono di più di 0,5 dKH |

Gli allarmi restano sconosciuti per i primi 14 giorni, mentre la vasca viene appresa; solo la sonda sospetta funziona da subito. Tutte le soglie sono regolabili.

Scegli le entità una volta. Questo servizio imposta anche le soglie:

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

Con un'entità dei test KH (l'ultima misura di una testa ReefDose, ad esempio), un test recente distingue un vero calo del KH da un effetto della CO2 o da un problema di sonda (`cause`) e, con la CO2, fornisce un KH stimato tra due test.

Con un'entità di calibrazione (la data dell'ultima regolazione della sonda), una calibrazione non richiede azioni: le letture vicine vengono scartate e lo storico segue il nuovo livello dopo 24 ore. Per una pulizia o un cambio d'acqua, attiva l'interruttore di pausa: si spegne da solo dopo 6 ore.

## Entità

Ogni acquario è un dispositivo con:

| Entità | Stato |
|---|---|
| `sensor.<aquarium>_fish` | Numero di pesci, per specie negli attributi |
| `sensor.<aquarium>_corals` | Numero di coralli, per specie negli attributi |
| `event.<aquarium>_feeding` | Ultima alimentazione, con tipo (alimentatore, scorciatoia, manuale) e fonte |
| `sensor.<aquarium>_feedings_today` | Alimentazioni dalla mezzanotte |
| `sensor.<aquarium>_water_monitoring` | Stato del monitoraggio, avanzamento dell'apprendimento negli attributi |
| `sensor.<aquarium>_ph_24_h_mean`, `sensor.<aquarium>_ph_swing_24_h` | Media e ampiezza di 24 h del pH |
| `sensor.<aquarium>_orp_without_the_ph_effect` | ORP senza l'effetto quotidiano del pH |
| `sensor.<aquarium>_kh_estimated` | KH stimato tra due test (richiede un test e la CO2) |
| `binary_sensor.<aquarium>_*` | I sei allarmi qui sopra |
| `switch.<aquarium>_pause_monitoring` | Sospende l'analisi |
| `sensor.<aquarium>_water_volume` | Volume d'acqua netto (L), letto dalla regolazione del dosaggio ReefDose dell'integrazione redsea |
| `sensor.<aquarium>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_no2`, `_no3`, `_po4`, `_nh3`, `_nh4`, `_o2`, `_salinity` | Ultimo test dell'acqua del parametro (KH, Ca, Mg, K, Sr, I, Fe, NO2, NO3, PO4, NH3, NH4, O2, salinità), con data e risultati recenti negli attributi; letto dalla regolazione del dosaggio ReefDose dell'integrazione redsea |

E il dispositivo *ReefTank catalog*:

| Entità | Stato |
|---|---|
| `update.reeftank_catalog` | Versione del catalogo installata e ultima pubblicata |
| `button.reeftank_catalog_check_for_updates` | Controlla subito se c'è una nuova versione |

## Pompe dosometriche Chihiros

Le pompe dosatrici Chihiros dell'una o dell'altra integrazione [chihiros](https://github.com/TheMicDiet/chihiros-led-control) (quella di TheMicDiet) o [quella di SH1FT-W](https://github.com/SH1FT-W/chihiros) (Bluetooth) sono pilotate senza modificarla. ReefTank aggiunge al dispositivo della pompa ciò che serve a ha-reef-card e alle dosatrici ReefTech:

- `doser_heads`: le entità della pompa, testa per testa, con le stesse chiavi qualunque sia l'integrazione (senza di esse la scheda non distingue le teste)
- per testa, il suo **integratore** (`doser_supplement`), scelto nel catalogo degli integratori; sceglierlo imposta la dimensione del contenitore dell'integrazione sul formato più grande venduto, e, finché il dosaggio assistito della testa è disattivato, il parametro che fa salire (con la sua potenza quando l'etichetta la indica)
- per testa, il suo **programma** (`doser_schedule`) nella forma di un programma ReefDose (singolo, 24 ore, timer, personalizzato, i giorni), inviato con il servizio `doser_schedule`: tramite l'editor di programma dell'integrazione di TheMicDiet, o `set_dosing_program` di quella di SH1FT-W.
  Una pompa non può comunicare il suo programma: uno impostato nell'app Chihiros non è noto. ReefTank indica allora `external` invece di mostrare la bozza dell'editor e deduce dal contatore della pompa, dopo una giornata intera, com'è quel programma (attributo `observed`: volume, orari con circa 5 minuti di precisione, solo i giorni in cui è stata vista una dose). È una stima: una dose manuale fatta dall'app vi è compresa. Salvare un programma da Home Assistant sostituisce quello dell'app
- per testa, la sua **dose giornaliera** (`doser_daily_dose`): quella del suo programma, o quella stimata (sconosciuta fino ad allora)
- per testa, il **dosaggio assistito** della ReefDose: i test dell'acquario su cui è posta la pompa (o dell'unico acquario), i volumi che la pompa dichiara dosati; una dose si applica al programma della testa, e viene proposta a `water_test` / `dose_advice` / `dose_apply`. Le sue entità sono nascoste finché è disattivato, tranne la modalità
- per testa, due attività di manutenzione: calibrazione (ogni 4 settimane, fatta da sola quando la pompa segnala una calibrazione) e sostituzione del tubo (ogni 6 mesi)
- i **test dell'acqua**, i **parametri** e gli **integratori** del [catalogo ReefTech](https://github.com/Elwinmage/reeftech-catalog), scaricati e tenuti aggiornati appena una pompa è pilotata (dispositivo *ReefTank dosing catalog*: un'entità di aggiornamento per sezione, aggiornamenti automatici, *Aggiorna ora*); prima del primo download e offline si usa la copia fornita con ReefTank

## Servizi

| Servizio | Effetto |
|---|---|
| `reeftank.feed` | Registra un'alimentazione (alimentatori sconosciuti a Home Assistant, script) |
| `reeftank.livestock_add` | Aggiunge animali all'inventario |
| `reeftank.livestock_remove` | Rimuove animali (perdite, cessioni) |
| `reeftank.monitoring_configure` | Sceglie le entità monitorate e le soglie |
| `reeftank.monitoring_reset` | Dimentica lo storico per imparare di nuovo (nuova sonda) |
| `reeftank.water_test` | Registra il risultato di un test dell'acqua (parametro, valore, data se non è adesso) |
| `reeftank.water_test_update` | Corregge il valore e/o la data di un risultato registrato (`at` come elencato dal sensore della chimica) |
| `reeftank.water_test_delete` | Rimuove un risultato registrato (test errato) |
| `reeftank.dose_advice` | Dà l'ultimo test di una chimica con la tendenza e la dose proposta da ogni dosatrice in dosaggio assistito; `water_test` risponde lo stesso quando viene chiesta una risposta |
| `reeftank.dose_apply` | Invia una dose proposta alla sua dosatrice (`advice`: l'id restituito con la proposta) |
| `reeftank.doser_schedule` | Invia un programma a una testa di una dosatrice Chihiros (`device_id`, `head`, `schedule` nella forma ReefDose) |

`aquarium` è il nome, l'id o l'id del dispositivo dell'acquario.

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

## Catalogo delle specie

Pesci, coralli e texture provengono dal [catalogo ReefTank](https://github.com/Elwinmage/reeftank-catalog), scaricato al primo avvio (github.com deve essere raggiungibile una volta) e poi tenuto aggiornato:

- una nuova versione si installa automaticamente; *Impostazioni → Dispositivi e servizi → ReefTank → Configura* lo disattiva;
- `button.reeftank_catalog_check_for_updates` controlla subito invece di attendere il prossimo controllo (ogni 12 ore);
- si scarica solo ciò che è cambiato, e un aggiornamento interrotto lascia il catalogo precedente al suo posto.

Le vostre specie vanno in `<config>/reeftank/catalog/` (stessa struttura del catalogo): compaiono nell'editor senza riavviare.

## In House View

[House View](https://github.com/Elwinmage/ha-house-view-component) disegna la vostra abitazione in 3D sulla dashboard: la pianta sul suo terreno, le luci, il meteo, le stagioni. Con ReefTank installato, i vostri acquari vi prendono posto:

- **Una zona grande come la vasca**: nell'editor di House View, *Zone toccabili* → *Aggiungi un acquario* posa un rettangolo su una parete (il fronte della vasca) o su un pavimento (il suo lato superiore), delle dimensioni indicate nella scheda **Acquario**
- **Dal vivo al suo posto**: la zona mostra la scheda acquario, con i pesci in movimento, nella vista scelta (altrimenti quella predefinita)
- **Un tocco** sulla zona apre la vista dell'acquario in una finestra, con i suoi dispositivi e le sue entità
- **Allarmi**: gli allarmi del monitoraggio dell'acqua compaiono nel badge degli allarmi di House View, senza nulla da impostare

Nulla da configurare dal lato di ReefTank: House View trova gli acquari da solo. La scheda acquario di [ha-reef-card](https://github.com/Elwinmage/ha-reef-card) deve essere installata.

House View in azione:

[![Guarda il video](https://img.youtube.com/vi/MyXz5AVbtJI/0.jpg)](https://www.youtube.com/watch?v=MyXz5AVbtJI)

## Riferimento tecnico

Modello dei dati, API WebSocket, pipeline di resa, comportamento dei pesci, formato degli sprite e aggiornamenti del catalogo: [riferimento tecnico](../../doc/en/technical.md) (in inglese).

## Sviluppo

I test coprono interamente l'integrazione e la CI lo garantisce. `scripts/gen_readme.py` rigenera questa pagina e le sue sette traduzioni: va modificato lui, non i file generati.

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python3 scripts/check_translation.py
python3 scripts/gen_readme.py
```
