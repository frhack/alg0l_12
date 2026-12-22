![M0_alg0l_12 in three-quarter view, with the Macchina Zero wordmark above a winter skyline](website/renders/noglass_tre_quarti.webp?v=0c2c910)

# M0_alg0l_12

**Local intelligence. Italian design. 1964.**

[Explore in 3D](https://frhack.github.io/M0_alg0l_12/#model) · [Italiano](README.it.md) · [STEP and STL](exports/) · [Open questions](https://github.com/frhack/M0_alg0l_12/issues)

What if the most interesting part of a computer for local AI was the angle of its screen?

M0_alg0l_12 is an independent desktop computer concept inspired by the [Macchina Zero](https://macchinazero.com/) community and the work of [antirez](https://github.com/antirez). A Mac mini would sit behind two iPhone 12 mini displays in a shell shaped by a small Italian television.

**Experimental, unofficial, unbuilt.** The renders come from the CAD.

## A television for the desk

Marco Zanuso and Richard Sapper tilted the face of the 1964 Brionvega Algol 11 towards the viewer. We reconstructed its side profile from photographs of [museum object IGB-9703](https://collezioni-online.museoscienza.org/detail/IT-MUST-NTR001-019329/brionvega-algol-11). At roughly 69% scale, the front would have been 182 mm wide. Narrowing it to 154 mm brings the black mask closer to the phones. The orange shell keeps the upward glance.

The [reconstruction notes](documentation/REVERSE_ENGINEERING.md) explain the uncertain dimensions and deliberate departures. The original photographs stay with the museum.

## Gallery

| Front | Side | Rear |
|---|---|---|
| ![Front](website/renders/noglass_frontale.webp?v=0c2c910) | ![Side](website/renders/noglass_laterale.webp) | ![Rear](website/renders/noglass_posteriore.webp) |

## Hardware

| Item | Value | Evidence |
|---|---|---|
| Compute | [Mac mini M4 Pro](https://support.apple.com/en-us/121555), 64 GB unified memory | Proposed configuration |
| Display | Two [iPhone 12 mini](https://support.apple.com/en-us/111877) devices stacked in landscape, 2340 × 1080 each | Device specs and CAD layout |
| Overall width × height × depth | ≈ 155 × 143 × 216 mm | CAD including trim |
| Opening and recess | 112.9 × 95.6 mm, 5.5 mm deep | CAD |
| Tilt and inactive strip | 15.7° ± 1°, ≈ 7.6 mm | Photo estimate and assumed 1 mm body gap |
| Hollow shell | 2.4 mm nominal wall, 14 through slots per side | CAD, no print test |
| Mac envelope | 127 × 127 × 50 mm, 22 mm assumed corner radius | [Geometric fit only](documentation/macmini_fit.json) |

## Local AI and the missing display driver

The intended path is a local model running in [antirez/ds4](https://github.com/antirez/ds4) via Metal, a macOS interface and two synchronised views of that interface. The [display script](blender/banner_screens.py) places the Macchina Zero wordmark on the top phone and the winter skyline on the bottom one. Both images are static. The transport, clock synchronisation and model choice are open. There is no working client or inference benchmark here.

## What works, what needs a workbench

- **Completed** — Parametric solids, hollow case, open grilles, exported meshes, renders and the interactive viewer. [Checks](cad/check.py) found no volume clashes between the five parts and the simplified Mac in their final positions.
- **In progress** — Planning the split, device retention and first print samples. The back is closed. A placement check says nothing about getting the Mac through the opening.
- **Open problems** — [Display sync](https://github.com/frhack/M0_alg0l_12/issues/1), [printing and assembly](https://github.com/frhack/M0_alg0l_12/issues/2), [airflow and heat](https://github.com/frhack/M0_alg0l_12/issues/3).
- **Help wanted** — A moving grid on two phones, a measured bezel coupon or a repeatable cooling test would each settle a real question.

The [roadmap](ROADMAP.md) starts with small experiments before a full print. Read [how to contribute](CONTRIBUTING.md) and post measurements with units and uncertainty.

## On the bench

Start with [config.yaml](config.yaml) and [cad/noglass.py](cad/noglass.py). The [build guide](documentation/COME_RIGENERARE.md) covers CadQuery, Blender, GLB and the site. For the website alone run `npm ci && npm run build`, then `python3 -m http.server 8000 --directory website`. The [technical sheet](documentation/SPECIFICHE.md) and [source list](references/sources.md) are in Italian.

## Credits and rights

Industrial design inspiration by Marco Zanuso and Richard Sapper. Local inference research by antirez and ds4 contributors. Display artwork adapted from [Macchina Zero](https://github.com/antirez/macchinazero/tree/ae2293ae986565027941e66f234d298d2a1563db) © 2026 Salvatore Sanfilippo ([MIT](website/macchinazero-MIT.txt)). The viewer uses Three.js, IBM Plex Mono and Pixelify Sans. This independent project has no affiliation with Macchina Zero, antirez, Apple or Brionvega.

Original work remains all rights reserved pending a licensing decision. Third-party notices and limitations are in the [disclaimer](DISCLAIMER.md).

---

This project started as a joke.

Unfortunately, we are beginning to take it seriously.

Contributions welcome.
