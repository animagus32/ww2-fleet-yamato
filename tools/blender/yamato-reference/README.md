# Battleship Yamato · Dual-source model

**English** | [中文](README.zh-CN.md)

Both the Blender project (`yamato-reference.blend`) and the [exhibit GLB](../../../runtime/yamato-reference/yamato.glb) carry the textures. The two collections in Blender are grouped by the mesh authors, and the three main turrets each have their own parent object. The "Battleship Yamato · Dual-source model" entry on the project home page opens this version; "Battleship Yamato single-ship exhibit" opens the original April 1945 exhibit.

![The whole ship of the new version](全舰预览.webp)

## Source models and changes

| Source | What this version uses | Assembly and materials |
| --- | --- | --- |
| tanklover, "Yamato", with the work description credited to Forever17th. [Work page](https://sketchfab.com/3d-models/yamato-d6c3ff1f15344a31b1120f48fd2718c5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | The hull, the decks, the bridge, the funnel, the aviation working area, the remaining fittings and the original paint scheme | The fore and aft ends of the hull are unified to 263 metres. The four propellers are split out while the original UVs are kept, each with its own hub as the pivot. Holes are painted back into the mesh surfaces that had lost their alpha channel in the original file. |
| GuillaumeCote, "Battleship Yamato". [Work page](https://blendswap.com/blend/5770) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) · [licence in the download package](../../../参考模型/Battleship%20Yamato/BLENDSWAP_LICENSE.txt) | The turret shells, the barrels, the canvas covers and the other outboard parts of the three main turrets, and the four searchlights on both sides of the funnel | The corresponding parts of the hull source model are removed and the parts are assembled on the turret rings and the lamp seats. The turret shells are re-unfolded and use tanklover's turret paint atlas; the barrels, the canvas and the lamps get their own materials. |

The online exhibit stand and Blender use the same set of meshes. In Blender the bow faces −Y and up is +Z; in the GLB the bow faces +Z and up is +Y. Clicking the three main turrets plays a demonstration, and the hull-bottom camera shows the four propellers. The start of the smoke is adjusted to the funnel mouths of the new mesh.

## Period and appearance

The material names of the original hull and decks carry `Yamato_1944`. The exhibit takes the combined appearance of the two source models; the month of the fittings is still under study. The 7 April 1945 aerial photograph is used to check the whole-ship outline. The ancillary equipment on the turret roofs, the tone of the wear and the mesh spacing remain uncertain. [NH 62581 aerial photograph archive](https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/sh-fornv/japan/japsh-xz/yamato-n.htm) · [Tamiya final-sortie model](https://www.tamiya.com/english/products/78025/index.html)

[The same-camera comparison of the old and the new version](两版对照.jpg) is taken from the two actual exhibits with the same viewport, lens, moment of the sailing and morning light. The broadside shows the silhouette of the bridge and the after mast; the top view shows the narrowing of the forward deck and the stern outline. The turret close-up checks the turret shell and the ring, the bridge close-up identifies the searchlights on both sides of the funnel, and the stern close-up shows the tracks and the working well.

### Paint and decks

This version uses a lightly worn display appearance. The large steel plates of the side keep their cold grey, and a little rust from the original texture shows through around the anchor areas, the seams and the fittings. The seams of the pale wooden deck and the passages in common use are slightly darker, and the iron-red bottom paint carries light scuffing. The reflection of the grey paint is also slightly pulled back. The degree of wear and the paint colours are chosen for the exhibit. [Same-camera comparison with the new paint of the previous version](表面翻新对照.jpg)

The build script reads the original textures from the download package and keeps the rivet detail, the plate seams and the wood grain through the luminance, then shades the wood, the steel plate and the bottom separately. The steel fittings and the turret shells share the same group of grey paint with a soft surface reflection. In the [surface zoning map](surface-zones.png) the green channel covers the wooden decks and the red channel covers the bottom antifouling paint. Combined with the original colour filter, the metal rings on the deck, the dark openings and the bright markings are kept.

## Rebuild and browse

Run from the repository root; the build inputs are `参考模型/ijn-yamato-battleship/source/yamato.zip` and `参考模型/Battleship Yamato/`. The script restores the relative library paths of the old BlendSwap file in a temporary directory and then moves the parts into the new project. The project has been reopened in Blender 5.3, and the 47 embedded textures and all library dependencies were checked.

```sh
rtk /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -Y --python-exit-code 1 -P tools/blender/yamato-reference/build.py
rtk make yamato-reference-exhibit
rtk make run
```

The local service entry is `/yamato-reference.html`. The [online exhibit](https://animagus32.github.io/ww2-fleet-yamato/) can be opened directly in the browser; the models, the sea, the sound and the historical photographs are packed with the page.
