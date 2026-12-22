![M0_alg0l_12 di tre quarti, con la scritta Macchina Zero sopra il paesaggio invernale](website/renders/noglass_tre_quarti.webp?v=tribute)

# M0_alg0l_12

**Local intelligence. Italian design. 1964.**

[Il tributo](https://frhack.github.io/M0_alg0l_12/?lang=it#design) · [English](README.md) · [Galleria](https://frhack.github.io/M0_alg0l_12/?lang=it#gallery) · [Questioni aperte](https://github.com/frhack/M0_alg0l_12/issues)

**Un tributo al design industriale italiano.** M0_alg0l_12 è una reinterpretazione indipendente e non commerciale del Brionvega Algol 11, disegnato nel 1964 da Marco Zanuso e Richard Sapper.

È nato come uno scherzo tra appassionati, ispirato alla community di [Macchina Zero](https://macchinazero.com/) e al lavoro di [antirez](https://github.com/antirez). E se al posto del tubo catodico mettessimo due iPhone e dietro ci fosse un Mac mini per l’IA locale?

**Concept sperimentale, non ufficiale.** Le immagini sono render. Non esiste ancora un prototipo fisico.

## Il tributo

La [Triennale di Milano](https://archivi.triennale.org/item/87494) racconta che l’Algol si poteva guardare anche appoggiato a terra. Ci ha conquistato proprio quel modo di guardare verso l’alto. Sulla scrivania, l’inclinazione porta i due piccoli schermi verso chi scrive.

Abbiamo ricostruito il profilo dalle fotografie dell’[esemplare IGB-9703](https://collezioni-online.museoscienza.org/detail/IT-MUST-NTR001-019329/brionvega-algol-11). Alla scala scelta il frontale sarebbe largo 182 mm. Lo abbiamo stretto a 154 mm e sostituito la calotta fumé con una mascherina nera. Tra i due display resta una sottile riga orizzontale.

## Galleria

| Fronte | Profilo | Retro |
|---|---|---|
| ![Fronte](website/renders/noglass_frontale.webp?v=tribute) | ![Profilo](website/renders/noglass_laterale.webp) | ![Retro](website/renders/noglass_posteriore.webp) |

## Hardware

| Voce | Valore | Riscontro |
|---|---|---|
| Calcolo | [Mac mini M4 Pro](https://support.apple.com/en-us/121555), 64 GB di memoria unificata | Ipotesi |
| Schermi | Due [iPhone 12 mini](https://support.apple.com/en-us/111877) orizzontali sovrapposti, 2340 × 1080 ciascuno | Schede tecniche e disposizione CAD |
| Larghezza × altezza × profondità | ≈ 155 × 143 × 216 mm | CAD con cornice |
| Apertura e incasso | 112,9 × 95,6 mm, profondità 5,5 mm | CAD |
| Inclinazione e fascia inattiva | 15,7° ± 1°, circa 7,6 mm | Stima fotografica e distanza ipotizzata di 1 mm tra i telefoni |
| Scocca cava | Parete nominale 2,4 mm, 14 feritoie passanti per lato | CAD, stampa da provare |
| Ingombro Mac | 127 × 127 × 50 mm, raggio stimato 22 mm | Verifica geometrica |

## IA locale e due metà dello stesso schermo

Il Mac eseguirebbe un modello locale con [ds4 di antirez](https://github.com/antirez/ds4) via Metal. L’interfaccia macOS invierebbe due viste sincronizzate ai telefoni. Il render mostra la scritta Macchina Zero sul telefono superiore e il paesaggio invernale su quello inferiore. Le due immagini sono statiche. Restano da scegliere il protocollo, la sincronizzazione e i pesi del modello. Mancano il client e le misure di prestazione.

## Stato e prossime prove

- **Completato** — CAD parametrico, scocca cava, griglie aperte, mesh e render. I controlli non rilevano sovrapposizioni di volume fra i cinque pezzi e il Mac semplificato nella posizione finale.
- **In corso** — Studio della divisione della scocca, dei fissaggi e dei primi campioni. Il retro è chiuso. Resta da dimostrare la sequenza di montaggio.
- **Problemi aperti** — [Sincronizzazione](https://github.com/frhack/M0_alg0l_12/issues/1), [stampa e assemblaggio](https://github.com/frhack/M0_alg0l_12/issues/2), [ventilazione e calore](https://github.com/frhack/M0_alg0l_12/issues/3).
- **Cerchiamo aiuto** — Una griglia in movimento sui telefoni, un campione di cornice misurato o un protocollo termico ripetibile.

La [roadmap](ROADMAP.md) parte da prove piccole prima della stampa completa. Per [contribuire](CONTRIBUTING.md) basta anche una misura con unità e incertezza.

## Progetto e crediti

La versione pubblica raccoglie il sito, i render e le [specifiche del concept](documentation/SPECIFICHE.md). I sorgenti CAD, i modelli 3D e i file per la fabbricazione restano fuori da questa edizione. Per vedere il sito in locale esegui `python3 -m http.server 8000 --directory website` dalla radice del repository.

Design di riferimento di Marco Zanuso e Richard Sapper. Inferenza locale di antirez e dei collaboratori di ds4. Grafica dei display adattata da [Macchina Zero](https://github.com/antirez/macchinazero/tree/ae2293ae986565027941e66f234d298d2a1563db) © 2026 Salvatore Sanfilippo ([MIT](website/macchinazero-MIT.txt)). Il sito usa IBM Plex Mono e Pixelify Sans. Il progetto è indipendente da Macchina Zero, antirez, Apple e Brionvega.

Tutti i diritti sui contributi originali restano riservati. Il progetto non rivendica diritti sul design dell’Algol 11 o sui marchi citati. Vedi [avvertenze e licenze di terzi](DISCLAIMER.md).

---

This project started as a joke.

Unfortunately, we are beginning to take it seriously.

Contributions welcome.
