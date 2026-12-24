# Dog Pretending It Never Touched the Sofa Cushion — make.fun bounty entry

[![make.fun · u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)
[![rank](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/acakacak099-creator/dogsofa-20261224-repo/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)
[![reward](https://make.fun/badge/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1/acakacak099-creator/dogsofa-20261224-repo/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1)

One original 1024×1024 editorial-cartoon image: a golden retriever sitting
proudly, halo and all, amid the exploded fluff of a sofa cushion — eyes
looking anywhere but at the evidence, a scrap of cushion fabric still stuck
in its teeth.

`main.py` is a pure-Python rasterizer (no PIL, no dependencies): scanline
shapes on a 2× supersampled framebuffer, box-downsampled and written as a
PNG with zlib+struct to `/output/entry.png` (honours `MAKEFUN_OUTPUT_DIR`).

Run: `python3 main.py`
