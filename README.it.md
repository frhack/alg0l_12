![M0_alg0l_12 di tre quarti, con la scritta Macchina Zero sopra il paesaggio invernale](website/renders/noglass_tre_quarti.webp?v=0c2c910)

# M0_alg0l_12

**Local intelligence. Italian design. 1964.**

[Esplora in 3D](https://frhack.github.io/M0_alg0l_12/?lang=it#model) · [English](README.md) · [STEP e STL](exports/) · [Questioni aperte](https://github.com/frhack/M0_alg0l_12/issues)

E se la parte più interessante di un computer per l’IA locale fosse l’inclinazione dello schermo?

M0_alg0l_12 è un progetto amatoriale indipendente ispirato alla community di [Macchina Zero](https://macchinazero.com/) e al lavoro di [antirez](https://github.com/antirez). L’idea è mettere un Mac mini dietro due iPhone 12 mini, dentro la sagoma di un piccolo televisore italiano.

**Concept sperimentale, non ufficiale. Nessun prototipo fisico.** Le immagini sono render del CAD.

## Un televisore sulla scrivania

Nel 1964 Marco Zanuso e Richard Sapper inclinarono il frontale del Brionvega Algol 11 verso lo spettatore. Abbiamo ricostruito il profilo dalle foto dell’[esemplare IGB-9703](https://collezioni-online.museoscienza.org/detail/IT-MUST-NTR001-019329/brionvega-algol-11). In scala al 69% circa, il frontale sarebbe largo 182 mm. Ridurlo a 154 mm avvicina la mascherina nera ai telefoni. La scocca arancione conserva lo sguardo verso l’alto.

Le [note di ricostruzione](documentation/REVERSE_ENGINEERING.md) distinguono stime e modifiche intenzionali. Le fotografie museali sono escluse.

## Galleria

| Fronte | Profilo | Retro |
|---|---|---|
| ![Fronte](website/renders/noglass_frontale.webp?v=0c2c910) | ![Profilo](website/renders/noglass_laterale.webp) | ![Retro](website/renders/noglass_posteriore.webp) |

## Hardware

| Voce | Valore | Riscontro |
|---|---|---|
| Calcolo | [Mac mini M4 Pro](https://support.apple.com/en-us/121555), 64 GB di memoria unificata | Ipotesi |
| Schermi | Due [iPhone 12 mini](https://support.apple.com/en-us/111877) orizzontali sovrapposti, 2340 × 1080 ciascuno | Schede tecniche e disposizione CAD |
| Larghezza × altezza × profondità | ≈ 155 × 143 × 216 mm | CAD con cornice |
| Apertura e incasso | 112,9 × 95,6 mm, profondità 5,5 mm | CAD |
| Inclinazione e fascia inattiva | 15,7° ± 1°, circa 7,6 mm | Stima fotografica e distanza ipotizzata di 1 mm tra i telefoni |
| Scocca cava | Parete nominale 2,4 mm, 14 feritoie passanti per lato | CAD, stampa da provare |
| Ingombro Mac | 127 × 127 × 50 mm, raggio stimato 22 mm | [Verifica geometrica](documentation/macmini_fit.json) |

## IA locale e due metà dello stesso schermo

Il Mac eseguirebbe un modello locale con [ds4 di antirez](https://github.com/antirez/ds4) via Metal. L’interfaccia macOS invierebbe due viste sincronizzate ai telefoni. Lo [script dei display](blender/banner_screens.py) dispone la scritta Macchina Zero sul telefono superiore e il paesaggio invernale su quello inferiore. Le due immagini sono statiche. Restano da scegliere il protocollo, la sincronizzazione e i pesi del modello. Mancano il client e le misure di prestazione.

## Stato e prossime prove

- **Completato** — CAD parametrico, scocca cava, griglie aperte, mesh, render e visualizzatore. I [controlli](cad/check.py) non rilevano sovrapposizioni di volume fra i cinque pezzi e il Mac semplificato nella posizione finale.
- **In corso** — Studio della divisione della scocca, dei fissaggi e dei primi campioni. Il retro è chiuso. Resta da dimostrare la sequenza di montaggio.
- **Problemi aperti** — [Sincronizzazione](https://github.com/frhack/M0_alg0l_12/issues/1), [stampa e assemblaggio](https://github.com/frhack/M0_alg0l_12/issues/2), [ventilazione e calore](https://github.com/frhack/M0_alg0l_12/issues/3).
- **Cerchiamo aiuto** — Una griglia in movimento sui telefoni, un campione di cornice misurato o un protocollo termico ripetibile.

La [roadmap](ROADMAP.md) parte da prove piccole prima della stampa completa. Per [contribuire](CONTRIBUTING.md) basta anche una misura con unità e incertezza.

## Sorgenti e crediti

Parti da [config.yaml](config.yaml) e [cad/noglass.py](cad/noglass.py). La [guida](documentation/COME_RIGENERARE.md) copre CadQuery, Blender, GLB e sito. Per il solo sito esegui `npm ci && npm run build` e poi `python3 -m http.server 8000 --directory website`. Vedi anche [specifiche](documentation/SPECIFICHE.md) e [fonti](references/sources.md).

Design di riferimento di Marco Zanuso e Richard Sapper. Inferenza locale di antirez e dei collaboratori di ds4. Grafica dei display adattata da [Macchina Zero](https://github.com/antirez/macchinazero/tree/ae2293ae986565027941e66f234d298d2a1563db) © 2026 Salvatore Sanfilippo ([MIT](website/macchinazero-MIT.txt)). Il sito usa Three.js, IBM Plex Mono e Pixelify Sans. Il progetto è indipendente da Macchina Zero, antirez, Apple e Brionvega.

Tutti i diritti sui materiali originali restano riservati in attesa di una decisione sulle licenze. Vedi [avvertenze e licenze di terzi](DISCLAIMER.md).

---

This project started as a joke.

Unfortunately, we are beginning to take it seriously.

Contributions welcome.
