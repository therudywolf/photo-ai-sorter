# Third-party components

photo-ai-sorter itself is under the PolyForm Noncommercial License 1.0.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). The source in this repository does not contain the components below and nothing is bundled: the launchers create a local `.venv` and `pip` installs them from PyPI (`requirements.txt`; licences read from the installed packages on 03.12.2026). A Docker image built from the Dockerfile holds the same packages, each under its own licence.

| Component | Used for | Licence |
|---|---|---|
| [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) | the window | MIT |
| [Pillow](https://github.com/python-pillow/Pillow) | images | MIT-CMU |
| [Requests](https://github.com/psf/requests) | API client | Apache-2.0 |
| [pillow-heif](https://github.com/bigcat88/pillow_heif) | HEIC and HEIF images | BSD-3-Clause; its wheels carry libheif (LGPL-3.0) |
| [opencv-python-headless](https://github.com/opencv/opencv-python) | video frames | Apache-2.0; its wheels carry FFmpeg libraries (LGPL-2.1) |
| [ImageHash](https://github.com/JohannesBuchner/imagehash) | perceptual hashes | BSD-2-Clause |
| [NumPy](https://numpy.org/) | arrays | BSD-3-Clause |
| [Send2Trash](https://github.com/arsenetar/send2trash) | recycle bin | BSD-3-Clause |
| [PyTorch](https://pytorch.org/) | CLIP inference | BSD-style (see the package) |
| [open-clip-torch](https://github.com/mlfoundations/open_clip) | OpenCLIP models | MIT |
| [windnd](https://github.com/cilame/windnd) (Windows) | drag and drop | MIT |
| pytest, Ruff (development only) | tests, lint | MIT |

FFmpeg is not committed to this repository. If you distribute a build that bundles `ffmpeg-runtime`, include the FFmpeg licence notices and the corresponding source information for the exact FFmpeg build you ship.

## CLIP weights

Fast CLIP downloads the weights on first use from OpenAI's public CDN into `data/clip_weights/`; they are not part of the repository. OpenAI's CLIP code is MIT-licensed. The CLIP model card describes the model as a research output and recommends in-domain testing before any deployed use: read it before you rely on the results.
