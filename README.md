![alg0l_12 in three-quarter view, with a pixel lighthouse at sunset](website/renders/noglass_tre_quarti.webp?v=coast)

# alg0l_12

**Local intelligence. Italian design. 1964.**

[The tribute](https://frhack.github.io/alg0l_12/#design) · [Italiano](README.it.md) · [Gallery](https://frhack.github.io/alg0l_12/#gallery) · [Open questions](https://github.com/frhack/alg0l_12/issues)

**A tribute to Italian industrial design.** alg0l_12 is an independent, non-commercial reinterpretation of the Brionvega Algol 11, designed by Marco Zanuso and Richard Sapper in 1964.

It began as a joke among hobbyists. What if two iPhones took the place of the picture tube, with a Mac mini behind them running local AI?

**Experimental, unofficial, unbuilt.** The images are renders.

## The tribute

As [Triennale Milano](https://archivi.triennale.org/item/87494) notes, you could watch the Algol even with the set sitting on the floor. That upward glance is what drew us to it. On a desk, the same tilt brings two small screens towards the person at the keyboard.

We traced the profile from photographs of [museum object IGB-9703](https://collezioni-online.museoscienza.org/detail/IT-MUST-NTR001-019329/brionvega-algol-11). At our chosen scale the front would have been 182 mm wide. We narrowed it to 154 mm and replaced the smoked cover with an open black mask. A thin horizontal line remains between the screens.

## Gallery

| Front | Side | Rear |
|---|---|---|
| ![Front](website/renders/noglass_frontale.webp?v=coast) | ![Side](website/renders/noglass_laterale.webp) | ![Rear](website/renders/noglass_posteriore.webp) |

## Hardware

| Item | Value | Evidence |
|---|---|---|
| Compute | [Mac mini M4 Pro](https://support.apple.com/en-us/121555), 64 GB unified memory | Proposed configuration |
| Display | Two [iPhone 12 mini](https://support.apple.com/en-us/111877) devices stacked in landscape, 2340 × 1080 each | Device specs and CAD layout |
| Overall width × height × depth | ≈ 155 × 143 × 216 mm | CAD including trim |
| Opening and recess | 112.9 × 95.6 mm, 5.5 mm deep | CAD |
| Tilt and inactive strip | 15.7° ± 1°, ≈ 7.6 mm | Photo estimate and assumed 1 mm body gap |
| Hollow shell | 2.4 mm nominal wall, 14 through slots per side | CAD, no print test |
| Mac envelope | 127 × 127 × 50 mm, 22 mm assumed corner radius | Geometric fit only |

## Local AI and the missing display driver

The Mac mini would run a local model and send two synchronised views of a macOS interface to the phones. The renders show a static test image with the project name above a lighthouse at sunset. The inference engine, model and display protocol remain open questions. No client or benchmark is available yet.

## What works, what needs a workbench

- **Completed** — Parametric solids, hollow case, open grilles, exported meshes and renders. Geometric checks found no volume clashes between the five parts and the simplified Mac in their final positions.
- **In progress** — Planning the split, device retention and first print samples. The back is closed. A placement check says nothing about getting the Mac through the opening.
- **Open problems** — [Display sync](https://github.com/frhack/alg0l_12/issues/1), [printing and assembly](https://github.com/frhack/alg0l_12/issues/2), [airflow and heat](https://github.com/frhack/alg0l_12/issues/3).
- **Help wanted** — A moving grid on two phones, a measured bezel coupon or a repeatable cooling test would each settle a real question.

The [roadmap](ROADMAP.md) starts with small experiments before a full print. Read [how to contribute](CONTRIBUTING.md) and post measurements with units and uncertainty.

## Project files

This public edition includes the website, renders and [concept specifications](documentation/SPECIFICHE.md). CAD sources, 3D models and fabrication files are outside its scope. To preview the site, run `python3 -m http.server 8000 --directory website` from the repository root.

## Credits and rights

Industrial design inspiration by Marco Zanuso and Richard Sapper. Original pixel art by the alg0l_12 project. The site uses IBM Plex Mono and Pixelify Sans. This independent project has no affiliation with Apple or Brionvega.

All rights reserved on original contributions. The project claims no rights over the Algol 11 design or the trademarks mentioned here. Third-party notices and limitations are in the [disclaimer](DISCLAIMER.md).

---

This project started as a joke.

Unfortunately, we are beginning to take it seriously.

Contributions welcome.
