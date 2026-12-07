# Astral Age — One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rizalarkana77/astral-age-sprint-one-minute/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rizalarkana77/astral-age-sprint-one-minute/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

An entry for the make.fun competition
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

A 48-second vertical pilot for an 80s New Age space magic fantasy
series. A hooded traveller in a teal cloak with magenta lining crosses
a crystal island, approaches a chrome ring gate, wakes a crystal
oracle, and raises her staff to the star temple — then returns for
the title card.

Everything is original to this entry: the four scene paintings in
`assets/` were generated for it, and `make_video.py` grades and crops
them into eight shots, draws the sigils and title cards, synthesises
the synth-pad score, renders `video.mp4`, and builds `keyframes.jpg`
with the sheet commands from the competition rules.

`main.py` is the sandbox entrypoint: it copies `keyframes.jpg` to
`$MAKEFUN_OUTPUT_DIR/entry.png` and prints that path.

## Rebuild

```sh
python3 make_video.py   # needs Pillow and ffmpeg
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
