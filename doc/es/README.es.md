# ReefTank 🐟
> Parte del [**ecosistema de proyectos ReefTech**](https://elwinmage.github.io/reeftank/)
>
> <a href="https://elwinmage.github.io/elwintech/es/"><img src="https://raw.githubusercontent.com/Elwinmage/elwintech/main/assets/icones/ha-house-view-component.webp" height="24" align="absmiddle" alt="ElwinTech" /></a> ReefTech es la parte de acuario de [**ElwinTech**](https://elwinmage.github.io/elwintech/es/) — toda la casa en Home Assistant, con su vista 3D animada.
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

# Idiomas disponibles: [<img src="https://flagicons.lipis.dev/flags/4x3/gb.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/README.md) [<img src="https://flagicons.lipis.dev/flags/4x3/fr.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/fr/README.fr.md) [<img src="https://flagicons.lipis.dev/flags/4x3/de.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/de/README.de.md) <img src="https://flagicons.lipis.dev/flags/4x3/es.svg" width="5%"/> [<img src="https://flagicons.lipis.dev/flags/4x3/it.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/it/README.it.md) [<img src="https://flagicons.lipis.dev/flags/4x3/nl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/nl/README.nl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pl.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pl/README.pl.md) [<img src="https://flagicons.lipis.dev/flags/4x3/pt.svg" width="5%"/>](https://github.com/Elwinmage/ha-reeftank-component/blob/main/doc/pt/README.pt.md)

Integración de Home Assistant detrás de la **tarjeta de acuario** de [ha-reef-card](https://github.com/Elwinmage/ha-reef-card): una imagen viva de su acuario, iluminada por sus lámparas reales, poblada de peces y corales animados, y con sus dispositivos y entidades encima.

Guarda los acuarios, sus imágenes y su fauna, registra las alimentaciones y mantiene al día el catálogo de especies. Nada propio de una marca: funciona con Red Sea, Aqua Medic o cualquier otro equipo que Home Assistant conozca.

<p align="center">
  <img src="../../doc/img/preview.webp" width="80%" alt="La tarjeta de acuario"/>
</p>

La tarjeta de acuario en acción:

[![Ver el video](https://img.youtube.com/vi/ZtYobmQZf9k/0.jpg)](https://www.youtube.com/watch?v=ZtYobmQZf9k)

<!-- ecosystem:start -->

## Proyectos relacionados

Los proyectos ReefTech encajan entre sí: las integraciones traen tu equipo a Home Assistant, la tarjeta lo muestra y lo controla, y el respaldo lo mantiene en marcha durante un corte. Cada uno funciona también por su cuenta.

<p align="center"><a href="https://elwinmage.github.io/reeftank/"><img src="https://raw.githubusercontent.com/Elwinmage/reeftank/main/assets/flower/ecosystem-flower.png" width="480" alt="ReefTech project ecosystem" /></a></p>

<table>
  <tr>
    <th width="100px"></th>
    <th>Proyecto</th>
    <th>Función</th>
    <th>Funciona con</th>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/main/icon.png" width="64" alt="ha-reefbeat-component" /></td>
    <td>🐠<br /><a href="https://github.com/Elwinmage/ha-reefbeat-component"><b>ha-reefbeat-component</b></a></td>
    <td>Dispositivos Red Sea ReefBeat, controlados localmente sin cloud: ReefATO+, ReefControl, ReefControl-Power, ReefDose, ReefLed, ReefMat, ReefRun y ReefWave.<br />blueprint de alertas para modos anómalos, calibraciones y batería baja. <a href="https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://raw.githubusercontent.com/Elwinmage/ha-reefbeat-component/refs/heads/main/blueprints/automation/redsea_alerts.en.yaml"><img src="https://my.home-assistant.io/badges/blueprint_import.svg" alt="Open your Home Assistant instance and show the blueprint import dialog with a specific blueprint pre-filled." /></a></td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-aquamedic-component/main/icon.png" width="64" alt="ha-aquamedic-component" /></td>
    <td>🌊<br /><a href="https://github.com/Elwinmage/ha-aquamedic-component"><b>ha-aquamedic-component</b></a></td>
    <td>Bombas Aqua Medic a través de la API cloud Gizwits: bombas de movimiento EcoDrift y SmartDrift, bombas DC Runner de retorno y de skimmer, bombas dosificadoras Reefdoser EVO 1, EVO 3 y EVO 5.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-vson-component/main/icon.png" width="64" alt="ha-vson-component" /></td>
    <td>🐟<br /><a href="https://github.com/Elwinmage/ha-vson-component"><b>ha-vson-component</b></a></td>
    <td>Comederos automáticos VSON a través de la API cloud VSON: el comedero WP8621 (alimentar, batería, aviso de poca comida) y detección genérica de cualquier otro dispositivo VSON. El WP8621 también puede funcionar totalmente local con ESPHome.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-maintenance-component/main/icon.png" width="64" alt="ha-reef-maintenance-component" /></td>
    <td>🐙<br /><a href="https://github.com/Elwinmage/ha-reef-maintenance-component"><b>ha-reef-maintenance-component</b></a></td>
    <td>Seguimiento de limpieza y desgaste del equipo que Home Assistant no puede consultar: bombas de movimiento, bombas de retorno, skimmers, reactores, todo lo que mantienes a mano.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/icon.png" width="64" alt="ha-reef-card" /></td>
    <td>🪸<br /><a href="https://github.com/Elwinmage/ha-reef-card"><b>ha-reef-card</b></a></td>
    <td>Vista gráfica interactiva de cada dispositivo en tu panel, y la única forma de editar programaciones avanzadas. Lee las tres integraciones mediante el contrato <code>reef_role</code> común, sin configuración del lado de la tarjeta. También dibuja los flujos de energía de reefbeatEnergyBackup. Su tarjeta de acuario da vida a su acuario con ha-reeftank-component.</td>
    <td>las cuatro integraciones, y ha-reeftank-component para el acuario</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reeftank-component/main/icon.png" width="64" alt="ha-reeftank-component" /></td>
    <td>🐟<br /><b>ha-reeftank-component</b><br /><i>(este repositorio)</i></td>
    <td>Una imagen viva de su acuario en el panel: su foto, iluminada por sus lámparas reales, con peces y corales animados, y sus dispositivos y entidades encima. Guarda los acuarios y su fauna, registra las alimentaciones.</td>
    <td>ha-reef-card</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reeftank-catalog/main/icon.png" width="64" alt="reeftank-catalog" /></td>
    <td>🐡<br /><a href="https://github.com/Elwinmage/reeftank-catalog"><b>reeftank-catalog</b></a></td>
    <td>Peces, corales y texturas de la tarjeta de acuario, descargados y mantenidos al día por ha-reeftank-component.</td>
    <td>ha-reeftank-component</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-colorimeter/main/icon.png" width="64" alt="reef-colorimeter" /></td>
    <td>🧪<br /><a href="https://github.com/Elwinmage/reef-colorimeter"><b>reef-colorimeter</b></a></td>
    <td>🚧 <b>En desarrollo.</b> Una cámara impresa en 3D y una cámara ESP32-S3 que leen en lugar del ojo los tests colorimétricos del agua (nitrato, nitrito, yodo…), solas o desde Home Assistant. Valores registrados en ha-reeftank-component, con su tendencia y la dosis que una ReefDose, una Reefdoser EVO o una bomba Chihiros en dosificación asistida propone a partir de ellos, aplicada tras su sí.</td>
    <td>ha-reeftank-component, y ha-reefbeat-component o ha-aquamedic-component para la dosificación asistida (Red Sea, Aqua Medic)</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reef-co2-scrubber/main/icon.png" width="64" alt="reef-co2-scrubber" /></td>
    <td>🫧<br /><a href="https://github.com/Elwinmage/reef-co2-scrubber"><b>reef-co2-scrubber</b></a></td>
    <td>🚧 <b>En desarrollo.</b> Un depurador de CO₂ con recirculación (cal sodada) impreso en 3D: el aire del vaso del skimmer vuelve a pasar por la cal sodada en lugar de salir a la habitación. Con su trampa de agua y su seguimiento en Home Assistant: desgaste de la cal sodada visto por una cámara, caudal de aire y nivel de la trampa, su propia tarjeta Lovelace y un blueprint para las tres alertas.</td>
    <td>por su cuenta: incluye su tarjeta Lovelace y su blueprint</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-blueprints/main/icon.png" width="64" alt="ha-reef-blueprints" /></td>
    <td>🐬<br /><a href="https://github.com/Elwinmage/ha-reef-blueprints"><b>ha-reef-blueprints</b></a></td>
    <td>Blueprints de automatización comunes a todo el ecosistema: mantenimientos vencidos encontrados por el contrato <code>reef_role</code>, dispositivos que dejaron de responder, una prueba periódica de calentadores y una vigilancia de relés. Ocho idiomas.</td>
    <td>las cuatro integraciones</td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/Elwinmage/reefbeatEnergyBackup/main/icon.png" width="64" alt="reefbeatEnergyBackup" /></td>
    <td>⚡<br /><a href="https://github.com/Elwinmage/reefbeatEnergyBackup"><b>reefbeatEnergyBackup</b></a></td>
    <td>Respaldo por batería ante cortes de luz. Un pack 24V LiFePO₄ gobernado por una Raspberry Pi, con degradación progresiva de la velocidad de las bombas según el estado de carga.</td>
    <td>por su cuenta, o junto a ha-reefbeat-component y ha-reef-card</td>
  </tr>
</table>

Todos están documentados juntos en la [página del proyecto ReefTech](https://elwinmage.github.io/reeftank/).

<!-- ecosystem:end -->

## Funciones

- **Su foto, viva**: contornee el agua en una foto de su acuario y la tarjeta la anima
- **Luz real**: el agua toma el color y la intensidad de sus lámparas (ReefLED o cualquier `light`), oscurecida de noche pero legible
- **Peces y corales** del [catálogo ReefTank](https://github.com/Elwinmage/reeftank-catalog): cardúmenes, nadadores de aguas abiertas, peces de arena, gobios que asoman de su madriguera, corales que se mecen con las bombas
- **Profundidad**: los peces pasan detrás de las rocas contorneadas y descansan sobre la arena de noche
- **Acuario dibujado**: ¿sin una buena foto del agua? Dibújela (agua, arena, texturas de roca) conservando el resto de la foto
- **Dispositivos y entidades** colocados en la imagen como miniaturas, o contorneados en ella, con clic; zonas que abren otra imagen (el sump en el mueble)
- **Alimentación**: comederos, atajos Red Sea o un servicio registran cada alimentación; los peces acuden al punto de alimentación
- **Inventario**: número de peces y corales como sensores, con su historial
- **Marino, de agua dulce o salobre**: elija el agua del acuario, el editor solo ofrece las especies que viven en ella
- **Pruebas de agua**: KH, Ca, Mg, NO3, PO4… introducidas desde la tarjeta, con un servicio o con [reef-colorimeter](https://github.com/Elwinmage/reef-colorimeter), que lee el vial en lugar del ojo, guardadas por parámetro como sensores con su historial
- **En su casa**: con [House View](https://github.com/Elwinmage/ha-house-view-component), el acuario se muestra en directo en su sitio en la vista 3D de su vivienda

## Instalación

### Instalación directa

Haga clic aquí para abrir el repositorio directamente en el Marketplace y pulse «Instalar»: [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Elwinmage&repository=ha-reeftank-component&category=integration)

### Búsqueda en el Marketplace

O busque «ReefTank» en *Ajustes > Marketplace*. En un Home Assistant anterior a 2026.11, los mismos pasos funcionan en HACS.

Añada después la integración (una entrada, nada que configurar; con HACS en un Home Assistant más antiguo, reinicie antes): [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=reeftank)

La tarjeta de acuario viene con [ha-reef-card](https://github.com/Elwinmage/ha-reef-card), que también hay que instalar.

## Primeros pasos

1. Añada una **Reef Aquarium Card** a un panel (`custom:reef-aquarium-card`).
2. En su editor, cree un acuario (**Nuevo acuario**) y luego **Editar la escena**.
3. **Vistas**: suba una foto de su acuario, contornee el agua, trace la línea de arena y las rocas.
4. **Dispositivos** y **Luz y corriente**: coloque sus dispositivos y entidades en la imagen, sitúe sus lámparas.
5. **Fauna**: añada sus peces y corales y guarde.

De la foto al acuario vivo, unos dos minutos cada uno: contornear el agua y las rocas, añadir la fauna y los dispositivos, seguir las lámparas y, por último, el acuario en House View. Un acuario de agua dulce:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-freshwater.webp" width="800" alt="Un acuario de agua dulce creado a partir de una foto"/>

… y un arrecife de 2000 L:

<img src="https://raw.githubusercontent.com/Elwinmage/ha-reef-card/main/doc/img/demo/aquarium-reef.webp" width="800" alt="Un arrecife de 2000 L creado a partir de una foto"/>

La configuración de la tarjeta solo contiene el id del acuario; todo lo demás lo guarda la integración:

```yaml
type: custom:reef-aquarium-card
aquarium: a1b2        # set by the card editor
view: front           # optional
render: static        # optional: static, light or full
```

## El editor de escena

Un diálogo a pantalla completa, abierto desde el editor de la tarjeta, con siete pestañas:

| Pestaña | Qué se hace en ella |
|---|---|
| **Acuario** | Nombre, agua (marina, dulce o salobre), dimensiones, el acuario de la nube correspondiente, luz con la que se tomaron las fotos, nivel de renderizado, oscuridad del agua de noche |
| **Vistas** | Las imágenes; para cada agua: contorno, línea de arena (delante y detrás), rocas y su profundidad, zonas clicables, fondo dibujado y sus texturas |
| **Dispositivos** | Sus dispositivos y entidades por planta y zona, arrastrados sobre la imagen |
| **Luz y corriente** | Las lámparas que iluminan cada agua y su posición; las bombas que mueven el agua |
| **Fauna** | Peces (especie, número, tamaño, refugio) y corales (especie, tamaño, colores, posición) |
| **Alimentación** | Las entidades que registran una alimentación, y dónde cae la comida |
| **Vigilancia** | Las entidades de pH, ORP, CO2 de la habitación y pruebas de KH, lo que indica una calibración, los umbrales de las alarmas y el estado de la vigilancia |

## Niveles de renderizado

Cada acuario se muestra en uno de tres niveles; una tarjeta puede bajarlo, por ejemplo en una tableta de pared lenta:

| Nivel | Muestra |
|---|---|
| **Estático** (`static`) | imagen, dispositivos y entidades |
| **Luz** (`light`) | más el color de las lámparas |
| **Completo** (`full`) | más peces y corales |

Una foto del cuarto técnico con sus dispositivos en vivo es un acuario `static` perfectamente válido.

## Vigilancia del agua

ReefTank compara su acuario con su propio historial reciente, en lugar de con límites universales, y lanza alarmas cuando se aparta de lo habitual. El pH y el ORP pueden venir de cualquier entidad numérica; un sensor de CO2 en la habitación es opcional. El pH no mide el KH: estas alarmas le indican cuándo hacer una prueba.

| Alarma | Se activa cuando |
|---|---|
| **pH por debajo de su nivel habitual** | La media de 24 h queda 0,1 por debajo de la mediana de los últimos 14 días. Con un sensor de CO2, `cause` indica si el CO2 de la habitación lo explica |
| **Amplitud del pH mayor de lo habitual** | La amplitud de 24 h supera la habitual en un 50 % |
| **Perfil diario del pH alterado** | Las últimas 4 horas se alejan de la forma habitual del día |
| **ORP por debajo de su nivel habitual** | El ORP, sin el efecto del pH, sigue 30 mV por debajo de su mediana durante 12 horas |
| **Sonda sospechosa** | Valor congelado 12 horas, ningún valor durante 2 horas, picos repetidos, un salto, o pH y ORP que dejan de moverse juntos durante 2 días |
| **KH que varía demasiado rápido** | Dos pruebas de KH seguidas difieren más de 0,5 dKH |

Las alarmas siguen desconocidas los primeros 14 días, mientras se aprende el acuario; solo la sonda sospechosa funciona desde el principio. Todos los umbrales se pueden ajustar.

Elija las entidades una vez. Este servicio también ajusta los umbrales:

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

Con una entidad de pruebas de KH (la última medida de un cabezal ReefDose, por ejemplo), una prueba reciente distingue un descenso real del KH de un efecto del CO2 o de un problema de sonda (`cause`) y, con el CO2, da un KH estimado entre dos pruebas.

Con una entidad de calibración (la fecha de último ajuste de la sonda), una calibración no requiere ninguna acción: se descartan las lecturas cercanas y el historial sigue el nuevo nivel tras 24 horas. Para una limpieza o un cambio de agua, encienda el interruptor de pausa: se apaga solo tras 6 horas.

## Entidades

Cada acuario es un dispositivo con:

| Entidad | Estado |
|---|---|
| `sensor.<aquarium>_fish` | Número de peces, por especie en los atributos |
| `sensor.<aquarium>_corals` | Número de corales, por especie en los atributos |
| `event.<aquarium>_feeding` | Última alimentación, con su tipo (comedero, atajo, manual) y su fuente |
| `sensor.<aquarium>_feedings_today` | Alimentaciones desde medianoche |
| `sensor.<aquarium>_water_monitoring` | Estado de la vigilancia, progreso del aprendizaje en los atributos |
| `sensor.<aquarium>_ph_24_h_mean`, `sensor.<aquarium>_ph_swing_24_h` | Media y amplitud de 24 h del pH |
| `sensor.<aquarium>_orp_without_the_ph_effect` | ORP sin el efecto diario del pH |
| `sensor.<aquarium>_kh_estimated` | KH estimado entre dos pruebas (necesita una prueba y el CO2) |
| `binary_sensor.<aquarium>_*` | Las seis alarmas anteriores |
| `switch.<aquarium>_pause_monitoring` | Suspende el análisis |
| `sensor.<aquarium>_water_volume` | Volumen de agua neto (L), leído por la regulación de dosificación ReefDose de la integración redsea |
| `sensor.<aquarium>_kh`, `_ca`, `_mg`, `_k`, `_sr`, `_i`, `_fe`, `_no2`, `_no3`, `_po4`, `_nh3`, `_nh4`, `_o2`, `_salinity` | Última prueba de agua del parámetro (KH, Ca, Mg, K, Sr, I, Fe, NO2, NO3, PO4, NH3, NH4, O2, salinidad), su fecha y los resultados recientes en los atributos; leído por la regulación de dosificación ReefDose de la integración redsea |

Y el dispositivo *ReefTank catalog*:

| Entidad | Estado |
|---|---|
| `update.reeftank_catalog` | Versión del catálogo instalada y última publicada |
| `button.reeftank_catalog_check_for_updates` | Comprueba al momento si hay una versión nueva |

## Bombas dosificadoras Chihiros

Las bombas dosificadoras Chihiros de una u otra integración [chihiros](https://github.com/TheMicDiet/chihiros-led-control) (la de TheMicDiet) o [la de SH1FT-W](https://github.com/SH1FT-W/chihiros) (Bluetooth) se controlan sin modificarla. ReefTank añade al dispositivo de la bomba lo que necesitan ha-reef-card y las dosificadoras ReefTech:

- `doser_heads`: las entidades de la bomba, cabezal por cabezal, con las mismas claves sea cual sea la integración (sin ellas la tarjeta no distingue los cabezales)
- por cabezal, su **suplemento** (`doser_supplement`), elegido en el catálogo de suplementos; elegirlo fija el tamaño del recipiente de la integración en el mayor envase vendido, y, mientras la dosificación asistida del cabezal está desactivada, el parámetro que sube (con su potencia cuando la etiqueta la indica)
- por cabezal, su **programa** (`doser_schedule`) con la forma de un programa ReefDose (único, 24 horas, temporizador, personalizado, los días), enviado con el servicio `doser_schedule`: por el editor de programa de la integración de TheMicDiet, o `set_dosing_program` de la de SH1FT-W.
  Una bomba no puede dar su programa: uno definido en la aplicación Chihiros no se conoce. ReefTank indica entonces `external` en lugar de mostrar el borrador del editor y deduce del contador de la bomba, tras un día entero, cómo es ese programa (atributo `observed`: volumen, horas con unos 5 minutos de precisión, solo los días en que se vio una dosis). Es una estimación: una dosis manual hecha desde la aplicación cuenta en ella. Guardar un programa desde Home Assistant sustituye el de la aplicación
- por cabezal, su **dosis diaria** (`doser_daily_dose`): la de su programa, o la estimada (desconocida hasta entonces)
- por cabezal, la **dosificación asistida** de la ReefDose: los tests del acuario donde está colocada la bomba (o del único acuario), los volúmenes que la bomba declara dosificados; una dosis se aplica al programa del cabezal, y se ofrece a `water_test` / `dose_advice` / `dose_apply`. Sus entidades están ocultas mientras está desactivada, salvo el modo
- por cabezal, dos tareas de mantenimiento: calibración (cada 4 semanas, hecha sola cuando la bomba indica una calibración) y cambio de tubo (cada 6 meses)
- los **tests de agua**, los **parámetros** y los **suplementos** del [catálogo ReefTech](https://github.com/Elwinmage/reeftech-catalog), descargados y mantenidos al día en cuanto se controla una bomba (dispositivo *ReefTank dosing catalog*: una entidad de actualización por sección, actualizaciones automáticas, *Actualizar ahora*); antes de la primera descarga y sin conexión se usa la copia incluida en ReefTank

## Servicios

| Servicio | Efecto |
|---|---|
| `reeftank.feed` | Registra una alimentación (comederos desconocidos para Home Assistant, scripts) |
| `reeftank.livestock_add` | Añade animales al inventario |
| `reeftank.livestock_remove` | Retira animales (bajas, cesiones) |
| `reeftank.monitoring_configure` | Elige las entidades vigiladas y los umbrales |
| `reeftank.monitoring_reset` | Olvida el historial para volver a aprender (sonda nueva) |
| `reeftank.water_test` | Registra el resultado de una prueba de agua (parámetro, valor, fecha si no es ahora) |
| `reeftank.water_test_update` | Corrige el valor y/o la fecha de un resultado registrado (`at` tal como lo lista el sensor de la química) |
| `reeftank.water_test_delete` | Elimina un resultado registrado (prueba fallida) |
| `reeftank.dose_advice` | Da la última prueba de una química con su tendencia y la dosis que propone cada dosificadora en dosificación asistida; `water_test` responde lo mismo cuando se pide una respuesta |
| `reeftank.dose_apply` | Envía una dosis propuesta a su dosificadora (`advice`: el id devuelto con la propuesta) |
| `reeftank.doser_schedule` | Envía un programa a un cabezal de una dosificadora Chihiros (`device_id`, `head`, `schedule` con la forma ReefDose) |

`aquarium` es el nombre, el id o el id de dispositivo del acuario.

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

## Catálogo de especies

Peces, corales y texturas vienen del [catálogo ReefTank](https://github.com/Elwinmage/reeftank-catalog), descargado en el primer arranque (github.com debe ser accesible una vez) y luego mantenido al día:

- una versión nueva se instala automáticamente; *Ajustes → Dispositivos y servicios → ReefTank → Configurar* lo desactiva;
- `button.reeftank_catalog_check_for_updates` comprueba al momento en lugar de esperar a la próxima comprobación (cada 12 horas);
- solo se descarga lo que ha cambiado, y una actualización interrumpida deja el catálogo anterior en su sitio.

Sus propias especies van en `<config>/reeftank/catalog/` (misma organización que el catálogo): aparecen en el editor sin reiniciar.

## En House View

[House View](https://github.com/Elwinmage/ha-house-view-component) dibuja su vivienda en 3D en el panel: su plano sobre su terreno, las luces, el tiempo, las estaciones. Con ReefTank instalado, sus acuarios ocupan su lugar en ella:

- **Una zona del tamaño del acuario**: en el editor de House View, *Zonas pulsables* → *Añadir un acuario* coloca un rectángulo en una pared (el frontal del acuario) o en un suelo (su parte superior), con el tamaño de las dimensiones de la pestaña **Acuario**
- **En directo en su sitio**: la zona muestra la tarjeta de acuario, con los peces en movimiento, en la vista que elija (su vista predeterminada si no)
- **Un toque** en la zona abre la vista del acuario en una ventana, con sus dispositivos y entidades
- **Alarmas**: las alarmas de la vigilancia del agua aparecen en el indicador de alarmas de House View, sin configurar nada

Nada que configurar del lado de ReefTank: House View encuentra los acuarios por sí solo. La tarjeta de acuario de [ha-reef-card](https://github.com/Elwinmage/ha-reef-card) debe estar instalada.

House View en acción:

[![Ver el video](https://img.youtube.com/vi/MyXz5AVbtJI/0.jpg)](https://www.youtube.com/watch?v=MyXz5AVbtJI)

## Referencia técnica

Modelo de datos, API WebSocket, cadena de renderizado, comportamiento de los peces, formato de sprites y actualizaciones del catálogo: [referencia técnica](../../doc/en/technical.md) (en inglés).

## Desarrollo

Las pruebas cubren toda la integración y la CI vela por ello. `scripts/gen_readme.py` regenera esta página y sus siete traducciones: hay que modificarlo a él, no a los archivos generados.

```bash
pip install -r requirements.test.txt
pytest -q --cov=custom_components.reeftank --cov-config=.coveragerc
ruff check . && ruff format --check .
pyright --project pyrightconfig.json
python3 scripts/check_translation.py
python3 scripts/gen_readme.py
```
