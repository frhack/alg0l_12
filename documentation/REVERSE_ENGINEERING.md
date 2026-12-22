# Ricostruzione della forma

## Fonti

Esemplare IGB-9703 del Museo Nazionale Scienza e Tecnologia di Milano: sei miniature da 400 x 267 px (1 px circa 0,9 mm sull'originale),
l'unica risoluzione raggiungibile. Nessuna correzione prospettica: focale e distanza sono ignote.
Il modello ligneo di Giovanni Sacchi (Triennale) descrive la forma come compenetrazione di due prismi rettangolari, quello dello schermo ruotato.

Attenzione ai nomi dei file museali: `_02` e' il profilo destro, `_03` il sinistro, `_04` il retro, `_05` la vista dall'alto.

## Metodo

1. **Contorno della scocca opaca**: segmentazione automatica (colore Lab + GrabCut), `analysis/extract_contours.py`.
2. **Calotta fume'**: semitrasparente, non segmentabile a questa risoluzione. 16 punti per foto digitalizzati a mano su ingrandimento quadrettato (`references/landmarks_side.json`), incertezza circa ±1 px.
3. **Fit**: poligono a 10 vertici raccordati (segmenti e archi tangenti), minimi quadrati robusti sulle due foto di profilo, `analysis/fit_geometry.py`.
4. **CAD**: lo stesso profilo (`cad/profile.py`) genera il solido; la silhouette del solido viene riproiettata sulle foto, `analysis/silhouette_comparison.py`.

## Risultati (stime fotografiche, non quote ufficiali)

| Grandezza | Valore | Incertezza |
|---|---|---|
| Altezza silhouette / profondita' | 0.656 | ±0,01 |
| Altezza corpo posteriore / altezza totale | 0.821 | ±0,015 |
| Inclinazione del piano schermo | 15.7° | ±1° |
| Pendenza del tetto del volume anteriore | 18.6° | ±1,5° |
| Pendenza del fondo sotto il frontale | 2.1° | ±1° |
| Larghezza retro / larghezza fronte | 0,913 | ±0,02 (lettura manuale) |

Scostamento silhouette CAD-foto: media 0.33%, 95° percentile 1.17%, massimo 2.15% della profondita' (obiettivo 2%).
Il profilo e' stato adattato sulle stesse due foto con cui lo si confronta: il numero misura la bonta' del fit, non una verifica indipendente.

## Discrepanza con la scheda museale

La scheda indica altezza 235 mm, larghezza 265 mm, lunghezza 315 mm. Con profondita' 315 mm la silhouette fotografata e' alta circa
207 mm (±4). L'ipotesi e' che i 235 mm includano maniglia o antenna; il modello usa il rapporto fotografico.

## Deviazioni volute dall'originale

- Larghezza frontale 154 mm invece di 182 mm (config `miniature.width_override`).
- Calotta fume' sostituita da una mascherina nera aperta, con bombatura ridotta da 7,5 a 3 mm e raccordo frontale da 6,8 a 4 mm.
- Griglia a 14 feritoie replicata anche sul lato destro (config `geometry.louvre_right`).
- Raggio degli spigoli longitudinali unico (media tra retro e fronte).
- Non modellati: maniglia, comandi, piedini, feritoie superiori, giunzione tra i semigusci, bombatura dei fianchi.
