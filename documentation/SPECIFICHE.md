# M0_alg0l_12 · specifiche del concept

| Voce | Valore | Origine e limiti |
|---|---|---|
| Ingombro L × A × P | circa 155 × 143 × 216 mm | mesh CAD con cornice. Frontale nominale 154 mm |
| Schermi | 2 iPhone 12 mini in orizzontale, impilati. OLED 5,4″, 2340 × 1080, 476 ppi ciascuno | [Apple](https://support.apple.com/en-us/111877) |
| Area attiva di un pannello | 124,87 × 57,63 mm | rettangolo teorico da pixel e ppi |
| Finestra visibile | 112,9 × 95,6 mm, incasso 5,5 mm | [CAD](../exports/noglass_scene.json) |
| Inclinazione | 15,7° dalla verticale (±1°) | stima fotografica |
| Fascia tra i pannelli | circa 7,6 mm | stima con 1 mm tra le scocche per i tasti |
| Mascherina sopra e sotto i telefoni | 1,47 mm | CAD, sottile e da provare |
| Calcolo proposto | Mac mini M4 Pro, 64 GB di memoria unificata | [Mac mini 2024](https://support.apple.com/en-us/121555) |
| Ingombro Mac | 127 × 127 × 50 mm | volume semplificato, raggio stimato 22 mm, senza connettori |
| Posizione Mac | 8 mm dal retro, rialzo 10 mm | [verifica geometrica](macmini_fit.json), supporti da progettare |
| Scocca | rosso arancio #E84216, mascherina nera, cornice cromata | parete nominale 2,4 mm. PETG è un candidato nel file di configurazione. Il materiale va scelto dopo le prove |
| Griglie | 14 asole passanti per lato, altezza 1,6 mm, lunghezza circa 65 mm | nel riferimento museale un lato ha solo due coppie |
| Inferenza | [ds4](https://github.com/antirez/ds4) su Metal | ipotesi. Pesi, memoria, SSD e prestazioni da verificare sulla specifica versione |

## Revisione della scocca

La versione estetica aveva scanalature cieche. La nuova versione usa un offset interno di 2,4 mm a partire dalle superfici originali, apre il frontale e sottrae la cornice e le asole. Il dorso è ancora chiuso. La mascherina rimane un pezzo distinto.

Il controllo in [cad/check.py](../cad/check.py) ricarica STEP e STL. Nella configurazione pubblicata i cinque pezzi sono solidi validi con mesh chiuse. Le 15 coppie fra i cinque solidi e il volume Mac hanno intersezione nulla entro 0,001 mm³. Un parallelepipedo alto 1 mm attraversa entrambe le pareti in ciascuna fila lasciando 1 mm alle estremità delle asole. Il fondo è campionato a 40, 80 e 110 mm dal retro. Questi controlli non certificano spessori minimi globali, percorso di inserimento, resistenza, portata d’aria o temperature. Mancano prototipo, misure reali dei dispositivi, cablaggio, fissaggi e collaudo.
