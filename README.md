# WWII Fleets · Yamato

Yamato as she was in April 1945: close views of the bridge, forward deck, stern and waterline, a side-by-side comparison with Haruna at the same scale, and a version merged from two source models.

**English** | [中文](README.zh-CN.md)

Repository: <https://github.com/animagus32/ww2-fleet-yamato> ·
Live site: <https://animagus32.github.io/ww2-fleet-yamato/>

WWII Fleets · Yamato is a standalone repository of the WWII Fleets project. It shares one browser kernel with the other scenes — see [ww2-fleet-core](https://github.com/animagus32/ww2-fleet-core).

## Pages

| Page | Contents |
| --- | --- |
| [Battleship Yamato](yamato.html) | April 1945 configuration · Full ship and deck details |
| [Yamato · Dual-source model](yamato-reference.html) | Two source models · Bridge, main turrets and aircraft deck |

## Running locally

Requires Python 3.13, `make` and a modern browser with WebGL 2 and JSON module imports. The front end uses plain HTML, CSS and JavaScript modules, so there is no build step.

```sh
make setup
make run
```

Open <http://127.0.0.1:8023/>. The server only listens on the loopback interface; run `make run PORT=8024` to use another port.

This repository does not provide a large-model decision endpoint; the pages only need the local static server.

## Offline exhibits

The offline exhibits pack the page, the models, the textures and the audio into a single HTML file that opens straight from the browser. This repository ships the following offline exhibits: `yamato.html`, `yamato-reference.html`.

```sh
yamato-exhibit: ## 导出大和号单舰展览
	$(PYTHON) tools/export_yamato.py
yamato-reference-exhibit: ## 导出大和号双底模版展览
	$(PYTHON) tools/export_yamato.py --reference
```

Every exhibit is also distributed as a GitHub Release attachment. The Blender projects are not part of the release; the rebuild commands live in the modelling notes under [tools/blender/](tools/blender/).

## Development and modelling

```sh
make check
```

This runs the Python and Node.js tests and checks the working diff for whitespace problems.

- Page logic, exhibits and replays, the WebGL scenes and the bilingual interface. [lib/](lib/)
- The GLB models, textures, audio and third-party runtime libraries the pages read. [runtime/](runtime/)
- The offline export scripts, the Blender sources and the modelling notes. [tools/](tools/)
- The Node tests for battles, scenes and replays, and the Python service and export checks. [tests/](tests/)

The modelling notes record the archival basis, the reconstruction choices and the rebuild commands. The native Blender projects (`.blend`) are large and are not published with the repository; they can be rebuilt from the sources. Running the pages and exporting the offline exhibits uses the assets under `runtime/`.

## Modelling notes

| Document | English | 中文 |
| --- | --- | --- |
| Yamato · modelling notes | [English](tools/blender/yamato/README.md) | [中文](tools/blender/yamato/README.zh-CN.md) |
| Yamato · frame-by-frame comparison with the Tamiya 78025 kit | [English](tools/blender/yamato/田宫78025逐图比对.md) | [中文](tools/blender/yamato/田宫78025逐图比对.zh-CN.md) |
| Yamato · dual-source model notes | [English](tools/blender/yamato-reference/README.md) | [中文](tools/blender/yamato-reference/README.zh-CN.md) |


## Kernel snapshot

This repository carries a snapshot of [ww2-fleet-core](https://github.com/animagus32/ww2-fleet-core): 8f10cd76c61aed614406bfda340ab34963858cb8. The kernel files sit at **the same relative paths**, so module references and asset manifests need no rewriting.

- Snapshot manifest: [vendor/core-manifest.json](vendor/core-manifest.json) (per-file sha256)
- Shared sea textures: `runtime/fleet/`; the third-party runtime and its licences: `runtime/vendor/`

Change the kernel in the project workspace and re-materialise this repository; do not edit the snapshot files here.

## Sources, credits and licence

The exhibit pages and the matching Blender notes list the photographs, models and reference material they rely on. When reusing third-party assets, follow the licence and attribution of the original work. The original code in this repository is MIT licensed — see [LICENSE](LICENSE); third-party assets keep their own terms.

- The browser runtime licences ship with the library files. [Three.js](runtime/vendor/three.LICENSE) · [meshoptimizer](runtime/vendor/meshoptimizer.LICENSE)
- Reference model credits and download sources: [参考模型/](参考模型/) (the folder name is kept from the source project).
