# Rebuilding the model

Run from the root. Use two environments because these versions of Blender and CadQuery need different NumPy versions. Tested on Linux with Python 3.12 for CAD and 3.11 for Blender. With uv-managed interpreters use `uv pip install --python .venv/bin/python` in place of pip as appropriate.

```sh
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
python3.11 -m venv .venv-render
.venv-render/bin/pip install -r blender/requirements.txt
.venv/bin/python cad/parameters.py
.venv/bin/python cad/noglass.py
.venv-render/bin/python blender/pixel_art.py noglass
.venv/bin/python cad/export_viewer.py
.venv/bin/python cad/check.py
.venv-render/bin/python blender/render_phones.py noglass 40 75 hero
.venv-render/bin/python blender/render_phones.py noglass 40 75 tre_quarti
for view in frontale laterale posteriore; do
  .venv-render/bin/python blender/render_phones.py noglass 24 75 "$view"
done
.venv-render/bin/python blender/web.py
```

- Edit config.yaml for scale, width and wall thickness. See cad/noglass.py for pocket, button gap and mask constants. Some config entries are planning notes. The numeric checks target the published twin-grille configuration.
- The active assembly uses the five noglass STEP/STL files and exports/noglass_scene.json. STL coordinates and raw GLB coordinates are in millimetres. The viewer uses Y up. Scale by 0.001 when importing raw GLB coordinates as metres.
- The GLB is built directly from the solids. The two display textures are generated locally. Cycles uses the STL exports and the same panel coordinates. Only WebP outputs are distributed. Camera, sample count and resolution are set by the render script arguments.
- For the original solid study call noglass.build(vented=False) in Python with cad on the import path. The earlier domed assembly algol_mini_outer_v1.step is a separate historical reference. Run cad/body.py to regenerate that variant and its intermediate STL files. cad/flush.py and blender/render.py are earlier studies.
- The historical silhouette reports concern the earlier study. Numerical reference data are included. For image analysis see [photo notes](../references/original_photos/LEGGIMI.md). Make analysis/out and renders first. Run analysis/extract_contours.py and analysis/fit_geometry.py before cad/body.py, then analysis/silhouette_comparison.py and analysis/views_comparison.py. Keep museum images and comparison plates local.

## Pages

Run `npm ci && npm run build` with Node 20+ then `python3 -m http.server 8000 --directory website`. Open http://localhost:8000/. The build bundles the Three.js viewer and license locally. No CDN, API key or AI service is needed. Pushes to main deploy website via Actions. Regenerate and commit changed CAD, GLB and WebP files before pushing. Pages does not run Blender.
