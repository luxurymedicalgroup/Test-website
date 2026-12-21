# 3D preview layer

This repo is a copy of the live site (LuxuryMedicalGroup, branch V3) with a 3D layer on top.
Every page from the live site is here, kept `noindex`, with root links made relative so the
preview works from a sub-folder.

- `assets/3d/lmg-3d.js`: small loader (no three.js). Checks the device, adds the HUD, 3D card
  tilt, pointer reticle and decoding labels, then lazy-loads the WebGL scene after page load.
  Falls back to a still image (`assets/3d/still.webp`) for reduced motion, Save-Data, low-memory or
  low-core devices, software WebGL, or if the frame rate stays low. `?3d=off` / `?3d=on` to test.
- `assets/3d/scene.min.js`: the three.js world, built from `_3d/src/scene.js` by `_3d/build.sh`.
- `_3d/build3d.py`: re-applies noindex, relative links and the 3D tags after copying fresh live files.

Refresh from live: copy V3 over (without CNAME or the .py scripts), then `python3 _3d/build3d.py`.
