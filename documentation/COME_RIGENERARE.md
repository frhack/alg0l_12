# Rebuilding the model

Run from the root. Use two environments because these versions of Blender and CadQuery need different NumPy versions. Tested on Linux with Python 3.12 for CAD and 3.11 for Blender. With uv-managed interpreters use `uv pip install --python .venv/bin/python` in place of pip as appropriate.

```sh
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
python3.11 -m venv .venv-render
.venv-render/bin/pip install -r blender/requirements.txt
.venv/bin/python cad/parameters.py
.venv/bin/python cad/noglass.py
.venv-render/bin/python blender/banner_screens.py
.venv/bin/python cad/export_viewer.py
.venv/bin/python cad/check.py
.venv-render/bin/python blender/render_phones.py noglass 40 75 hero
.venv-render/bin/python blender/render_phones.py noglass 16 75 tre_quarti
.venv-render/bin/python blender/render_phones.py noglass 16 75 frontale
for view in laterale posteriore; do
  .venv-render/bin/python blender/render_phones.py noglass 24 75 "$view"
done
.venv-render/bin/python blender/web.py
```

- Edit config.yaml for scale, width and wall thickness. See cad/noglass.py for pocket, button gap and mask constants. Some config entries are planning notes. The numeric checks target the published twin-grille configuration.
- The active assembly uses the five noglass STEP/STL files and exports/noglass_scene.json. STL coordinates and raw GLB coordinates are in millimetres. The viewer uses Y up. Scale by 0.001 when importing raw GLB coordinates as metres.
- The GLB is built directly from the solids. The two display textures are generated locally. Cycles uses the STL exports and the same panel coordinates. Only WebP outputs are distributed. Camera, sample count and resolution are set by the render script arguments.
- For the original solid study call noglass.build(vented=False) in Python with cad on the import path. The earlier domed assembly algol_mini_outer_v1.step is a separate historical reference. Run cad/body.py to regenerate that variant and its intermediate STL files. cad/flush.py and blender/render.py are earlier studies.
- The historical silhouette reports concern the earlier study. Numerical reference data are included. For image analysis see [photo notes](../references/original_photos/LEGGIMI.md). Make analysis/out and renders first. Run analysis/extract_contours.py and analysis/fit_geometry.py before cad/body.py, then analysis/silhouette_comparison.py and analysis/views_comparison.py. Keep museum images and comparison plates local.

## Display artwork

The default pair uses the [Macchina Zero masthead](https://github.com/antirez/macchinazero/tree/ae2293ae986565027941e66f234d298d2a1563db/web) under its [MIT license](../website/macchinazero-MIT.txt). The included logo.svg is the upstream wordmark. The static night.png is a 520 × 52 frame from landscape.js and sky.js at 2026-12-22 17:10 UTC, brand width 140 px, wordmark top 15 px, reduced motion. The two inputs are stored in blender/masthead for offline builds.

The generator centres the two words separately on the upper panel and crops the moon, dome and tree together on the lower panel. It computes the visible areas from the CAD opening and optical gap. No external scripts run in the viewer. Keep the notice with redistributed artwork.

## Pages

Run `npm ci && npm run build` with Node 20+ then `python3 -m http.server 8000 --directory website`. Open http://localhost:8000/. The build bundles the Three.js viewer and license locally. No CDN, API key or AI service is needed. Pushes to main deploy website via Actions. Regenerate and commit changed CAD, GLB and WebP files before pushing. Pages does not run Blender.
