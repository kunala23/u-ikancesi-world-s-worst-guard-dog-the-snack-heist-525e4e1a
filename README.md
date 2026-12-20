# World's Worst Guard Dog: The Snack Heist

[![make.fun · u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/kunala23/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/kunala23/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

A wordless sight gag, drawn entirely from code: the guard dog on duty —
cap, collar and star badge all present and correct — beams with dopey
pride, gives the viewer a thumbs-up, and holds the loot sack open while a
tiny masked raccoon on the kitchen counter stuffs its cheeks, winks, and
hoists a bitten cookie bigger than its own head. The abandoned food bowl
and the crumb trail say the rest. No words, captions or labels anywhere.

`main.py` is a small standard-library-only rasteriser (ellipses, polygons,
thick strokes, arcs) plus a hand-rolled PNG encoder, so it runs anywhere
Python 3 does — no Pillow, no network, no assets.

## Run

```sh
python3 -P -s main.py
```

Writes a 1024×1024 PNG (about 33 KB, well under the 1 MiB gate) to
`/output/entry.png`, or to `./output/entry.png` when `/output` does not
exist.

## Test

```sh
python3 -m unittest -v test_main
```

Checks the PNG signature, the exact 1024×1024 dimensions, the 1 MiB size
gate, and that rendering is deterministic.

## License

MIT — see [LICENSE](LICENSE).
