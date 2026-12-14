# Loaf Achieved — Flour-Dusted Robot

[![make.fun bounty](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/xieerbtanm-ship-it/loaf-achieved-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/xieerbtanm-ship-it/loaf-achieved-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot that has clearly lost a fight with a bag of
flour — apron and face dusted white, one glowing eye squinting with pride,
both arms hoisting a hilariously lopsided sourdough loaf that leans like it
might slide off the board. Warm inviting kitchen, hopeful face and sagging
loaf at the centre of the joke, no text in the image.

The picture is drawn entirely by a program (`main.py`, Pillow, supersampled
for smooth edges) — no image assets, no fonts.

## How to run

```bash
pip install Pillow
python3 main.py
```

Writes a 1024x1024 PNG (at most 1 MiB) to `/output/entry.png`, falling back
to `./output/entry.png` if `/output` is not writable, and verifies the
dimensions and file size before exiting.

## License

MIT
