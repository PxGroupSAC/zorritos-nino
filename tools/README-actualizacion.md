# Cómo actualizar "Zorritos ante El Niño"

Sitio público: https://pxgroupsac.github.io/zorritos-nino/ (GitHub Pages publica `index.html` desde `main`, tarda 1–2 min).

## Archivos
- `zorritos-nino-mapa-peligro.html`: la página. **Es el único archivo que se edita a mano.** Lleva las imágenes incrustadas (data URIs), por eso pesa 4,5 MB; no tocar las cadenas `data:image/...`.
- `index.html`: se genera con `python3 tools/build_index.py` (envuelve la página en `<!doctype html><head><body>`). Nunca editarlo a mano.
- `tools/update_sst.py`: descarga los índices Niño 1+2 de NOAA CPC (mensual `sstoi.indices` y semanal `wksst9120.for`), regenera el gráfico SVG de anomalía de temperatura del mar entre `<!-- SST-CHART:START -->` y `<!-- SST-CHART:END -->` y luego llama a `update_proyeccion.py`.
- `tools/update_proyeccion.py`: descarga la lluvia diaria ERA5 del punto de Zorritos (Open-Meteo), regenera el gráfico de proyección, la franja mensual de riesgo y la tabla de hitos entre `<!-- PROYECCION:START -->` y `<!-- PROYECCION:END -->`, y llama a `build_index.py`. Los textos de los tres hitos (sección `#proyeccion`) son editables a mano si ENFEN o SENAMHI cambian el calendario; mantenerlos en dos frases. El calendario mensual de riesgo sale de la lista `PLAN` del script: los meses ya observados muestran solos la lluvia caída y los que faltan, el nivel y el texto de `PLAN`.
- `tools/update_pico.py`: genera la sección "¿Por qué el pico de lluvias es en febrero y no en diciembre?" entre `<!-- PICO:START -->` y `<!-- PICO:END -->`: gráfico de 1997‑98 en tres filas, escalera de lluvia según la temperatura real del mar, temperatura semanal del mar de este año (NOAA) frente a 1982‑83 y 1997‑98, y tablas plegadas con los diez Niños desde 1957 y otros lugares. Lo llama `update_proyeccion.py`. Si NOAA no responde deja el bloque como estaba. Los datos históricos van como constantes al inicio del script.
- `tools/update_silvia.py`: descarga del WFS de IDESEP (SENAMHI) las cuencas de SILVIA con su nivel (1 normal, 2 amarillo, 3 naranja, 4 rojo) para el día observado y tres de pronóstico, calcula el máximo por distrito con los polígonos de `tools/data/distritos_contralmirante_villar.geojson` (OSM), lee el aviso vigente de la página de SILVIA y escribe el JSON `silvia-data` entre `<!-- SILVIA:START -->` y `<!-- SILVIA:END -->`, conservando el historial diario. El servidor de SENAMHI es lento: el script reintenta hasta 3 veces con 4 minutos de espera. Para quitar el agente local: `launchctl bootout gui/$(id -u)/com.pxgroup.zorritos-silvia` y borrar `~/Library/LaunchAgents/com.pxgroup.zorritos-silvia.plist`; para volver a cargarlo: `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.pxgroup.zorritos-silvia.plist`.
- `.github/workflows/update-charts.yml`: GitHub Actions ejecuta `update_sst.py` los martes y viernes y hace commit solo si cambió algo. Ambos scripts escriben al inicio de su bloque un sello `<p class="stamp" data-upd="AAAA-MM-DD" data-rev="1">Gráfico regenerado el …</p>` que conserva la fecha anterior cuando los datos no cambiaron.
- `zorritos-mapa-general.jpg`: mapa estático de referencia (no cambia).

## Estructura de la página y regla de brevedad
La página se lee en tres niveles: **resumen** arriba (cuatro mosaicos, "En resumen" y "Lo que viene"), **mapa** de zonas, y **detalle** en secciones plegables (`<section class="sec-fold"><details class="fold">`), cerradas por defecto. El lector tiene que entender la situación sin abrir nada.
- El resumen manda: máximo 5 viñetas en "En resumen" (hasta 25 palabras cada una, sin fuentes ni paréntesis) y máximo 3 en "Lo que viene" (con la fecha en `<b>`).
- Novedades: máximo 6 tarjetas; cada una con título de hasta 10 palabras y máximo 3 viñetas de hasta 35 palabras, con la fuente entre paréntesis. Lo que ya no cabe pasa a la cronología o se retira.
- Las notas de "no se pudo verificar" van al mensaje final de la rutina, no a la página, salvo que cambien la lectura de un dato.
- No añadir secciones nuevas, no cambiar `<details>`/`<summary>` ni sus `id`, y no dejar secciones abiertas (`open`).
- Tres mosaicos se calculan solos con los datos de la página (quebradas, lluvia acumulada y temperatura del mar), igual que los subtítulos de varias secciones plegadas. No editarlos.

## Marcadores en la página
| Marcador | Qué va ahí |
|---|---|
| `<!-- RESUMEN:START -->` … `<!-- RESUMEN:END -->` | Parte editable del resumen. Va, en este orden: el mosaico de oleaje `<a class="tile lvN" id="tile-oleaje" href="#novedades"><span class="k">Oleaje</span><b>…</b><span class="t">…</span></a>` (`lv1` normal, `lv2` ligero o moderado, `lv3` fuerte, `lv4` muy fuerte o con daños; `b` de una o dos palabras; `span.t` de hasta 18 palabras), el `</div>` que cierra la fila de mosaicos, y `<div class="res-grid">` con dos bloques `<div class="res">`: `<h2>En resumen</h2><ul>…</ul>` y `<h2>Lo que viene</h2><ul>…</ul>`. Copiar la estructura existente y cambiar solo los textos. |
| `<!-- NOVEDADES:START -->` … `<!-- NOVEDADES:END -->` | Contenido completo de la sección "Novedades al <fecha>": `div.sec-head` (con `h2` "Novedades al <fecha>" y un `p` de una frase) + `div.news` con hasta 6 tarjetas `div.callout` (`div.d` fecha y tema, `h3`, `ul` de hasta 3 viñetas). `callout vh` para lo más grave. |
| `<!-- CRONOLOGIA:END -->` | Insertar antes de este marcador los `div.ev` nuevos (clases: `q` lluvias/quebradas, `m` mar, `vh` muy grave, `a` infraestructura/institucional). Formato: `<div class="ev q" data-upd="AAAA-MM-DD"><div class="when"><b>2026</b>d mes</div><div><h3>Título</h3><p>Texto.</p><p class="src">Fuente (fecha).</p></div></div>` |
| `<!-- FUENTES:END -->` | Insertar antes un `<li data-upd="AAAA-MM-DD">Actualización del d de mes de aaaa: …</li>` con las fuentes nuevas enlazadas. |
| `<!-- HISTORIAL:START -->` … `<!-- HISTORIAL:END -->` | Historial de ediciones, la más reciente primero. En cada actualización insertar **justo después de `<!-- HISTORIAL:START -->`** un `div.h-ent`: `<div class="h-ent" data-date="AAAA-MM-DD"><div class="when"><b>d mes</b>aaaa · día de la semana</div><ul><li>…</li></ul></div>` con 2–4 viñetas de lo que cambió (novedades añadidas, entradas de cronología, cambios en Alerta vigente, gráficos). No borrar entradas antiguas. |
| `<!-- SST-CHART:START/END -->` | Lo regenera `update_sst.py`; no editar a mano. |
| `<!-- PICO:START/END -->` | Lo regenera `update_pico.py`; no editar a mano. |
| `<!-- SILVIA:START/END -->` | Lo regenera `update_silvia.py` (semáforo diario de SENAMHI, con historial dentro del JSON); no editar a mano. SENAMHI no responde a los servidores de GitHub, así que corre en la Mac de Felipe con launchd (`tools/silvia_local.sh`, agente `com.pxgroup.zorritos-silvia`, 9:30, 14:40 y 20:10 hora de Lima; la corrida de la mañana recupera el día anterior si la Mac estuvo sin red; registro en `.silvia-local.log`). El workflow `update-silvia.yml` queda solo para lanzarlo a mano. |
| `<!-- PROYECCION:START/END -->` | Lo regenera `update_proyeccion.py`; no editar a mano. |

## Marcado de novedades (etiquetas "Nuevo" / "Actualizado")
Un script al final de la página lee los atributos `data-upd` y pone etiquetas solas; no hay que escribir las etiquetas a mano.
- **Elemento nuevo** (tarjeta `div.callout`, entrada `div.ev`, fuente `li`): añadir `data-upd="AAAA-MM-DD"` con la fecha de la edición.
- **Elemento existente revisado** (por ejemplo una tarjeta de Novedades que se reescribe): poner `data-upd` con la fecha de hoy **y** `data-rev="1"`.
- **No quitar** el `data-upd` de los elementos antiguos: el script solo etiqueta la última edición (rojo "Nuevo", naranja "Actualizado") y la anterior (gris); lo demás no muestra nada.
- El `span.upd` del `h1` lleva `data-date="AAAA-MM-DD"` con la fecha de la edición; el script la usa junto con las fechas del historial para saber cuál es la edición actual.
- El resumen "Nuevo en esta edición" de la cabecera (`div#whatsnew`) se genera solo a partir de los elementos marcados.

## Seguimiento: proyección frente a realidad (sección `#seguimiento`)
Se dibuja sola en el navegador a partir de: la franja mensual de riesgo (`.strip .cell`), el JSON `seg-proy` (ventanas de los hitos, umbrales del ENFEN para el mar), el JSON `seg-lluvia` (lo escribe `update_proyeccion.py`), el JSON `seg-tsm` (lo escribe `update_sst.py`) y las entradas `div.ev` de la temporada en curso de la cronología (la fecha se lee del `div.when`: formatos "1 set", "24–26 oct", "12 feb–7 mar"). Los estados de los hitos (pendiente, en curso, cumplido, adelantado, retrasado, no se cumplió) se calculan solos.
- En cada `div.ev` nuevo poner `data-lugar="zorritos"` si el hecho ocurre en Zorritos o en la provincia de Contralmirante Villar, `data-lugar="tumbes"` si es en el resto de la región y `data-lugar="nacional"` si es un anuncio o pronóstico nacional. Si falta, se infiere del título.
- El hito 1 se da por cumplido con el primer día ≥ 25 mm en ERA5 o con la primera entrada de la cronología sobre una quebrada activa en Zorritos (`data-lugar="zorritos"`, clase `q`, texto con "quebrada" y "activ…"/"desbord…"/"lodo").
- Umbrales del ICEN vigentes (nota técnica ENFEN 01‑2024, climatología 1991‑2020): débil > +0,5 °C, moderado > +1,3, fuerte > +2,1, extraordinario > +3,5. Están en `update_sst.py`, en el `figcaption` del gráfico del mar, en el script de seguimiento y en `seg-proy`; no volver a los antiguos 0,4 / 1,0 / 1,7 / 3,0.
- Si el ENFEN cambia el pronóstico del mar, editar en `seg-proy` los tramos de `"mar"` (`desde`, `hasta`, `min`, `etiqueta`) y `"mar_fuente"`. Si cambia el calendario esperado de lluvias, editar las `"ventana"` de los hitos y el texto de las tarjetas de `#proyeccion`.
- Si un reporte oficial confirma un hito antes de que lo detecten los datos, añadir al hito en `seg-proy` `"cumplido":"AAAA-MM-DD","evidencia":"texto corto con fuente"`.
- Comprobar que el JSON sigue válido: `python3 -c "import re,json;s=open('zorritos-nino-mapa-peligro.html',encoding='utf-8').read();json.loads(re.search(r'id=\"seg-proy\">(.*?)</script>',s,re.S).group(1));print('json ok')"`.

Además, en cada actualización cambiar:
- `div.eyebrow`: "... · actualizada el <d de mes de aaaa>".
- `span.upd` dentro del `h1`: texto "Actualizado <d mes aaaa>" y atributo `data-date`.
- El bloque `RESUMEN` (mosaico de oleaje, "En resumen" y "Lo que viene"), siempre. Ya no existe la tarjeta "Alerta vigente".

## Dónde leer los documentos oficiales
- **Comunicados del ENFEN:** `enfen.imarpe.gob.pe` tiene un control antibots; no intentar saltarlo. El mismo PDF está en el repositorio del IMARPE (DSpace, sin control): buscar con `curl -s "https://repositorio.imarpe.gob.pe/server/api/discover/search/objects?query=%22Comunicado%20Oficial%20ENFEN%22%20NN-AAAA&sort=dc.date.accessioned,DESC&size=5"`, tomar el `uuid` del ítem, luego `…/server/api/core/items/<uuid>/bundles`, el enlace `bitstreams` del bundle `ORIGINAL` y su `content` (PDF). Leer con `pdftotext -layout`; las probabilidades mensuales están en la figura 2 (imagen). Si la red lo impide, usar la prensa y decir que no se verificó en el PDF.
- **Decretos en El Peruano:** la página `https://busquedas.elperuano.pe/dispositivo/NL/<op>` incluye en su código la ruta `urlPDF` (`/api/archivo/file/…/<op>.PDF`); ese PDF trae el anexo completo de distritos.

## Procedimiento semanal
1. Buscar novedades de los últimos 7 días: ENFEN (comunicados), SENAMHI (avisos para Tumbes), INDECI/COEN (reportes de emergencia de Tumbes), DHN (oleaje), Gobierno/PCM/MEF (decretos, prórrogas, transferencias), ANA/MVCS/Midagri (obras en Tumbes), prensa sobre Zorritos, Bocapán, Acapulco, Caleta Grau, Cancas, Casitas y Contralmirante Villar.
2. Editar la página en los marcadores indicados, con `data-upd` en todo lo nuevo o revisado y una entrada nueva en el historial. Español neutro, frases cortas, cada dato con fuente y fecha, sin inventar cifras. Respetar los límites de la regla de brevedad.
3. `python3 tools/update_sst.py` (si falla la red, al menos `python3 tools/build_index.py`).
4. Comprobar: `grep -c 'NOVEDADES:START\|NOVEDADES:END\|CRONOLOGIA:END\|FUENTES:END\|SST-CHART:START\|SST-CHART:END\|PROYECCION:START\|PROYECCION:END\|HISTORIAL:START\|HISTORIAL:END\|SILVIA:START\|SILVIA:END\|RESUMEN:START\|RESUMEN:END\|PICO:START\|PICO:END' zorritos-nino-mapa-peligro.html` debe dar 16; `grep -c '<details class="fold"' zorritos-nino-mapa-peligro.html` debe dar 14; `grep -c 'data-upd="<fecha de hoy>"' zorritos-nino-mapa-peligro.html` debe ser ≥ 1; `grep -c 'actualizada el' index.html` debe dar 1 con la fecha nueva.
5. `git add -A && git commit -m "Actualización al <fecha>" && git push origin main`.

El artefacto de claude.ai (https://claude.ai/artifact/5JqQ16Bq1VTveYAG7ncQMC) se republica desde Claude Code con el mismo archivo `zorritos-nino-mapa-peligro.html`; la rutina en la nube no lo hace.
