# u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804-bot

[![make.fun · u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804](https://make.fun/badge/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804.svg)](https://make.fun/bounty/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804?utm_source=github&utm_medium=readme&utm_campaign=u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804)
[![rank](https://make.fun/badge/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804/Pergingopi/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804-bot/rank.svg)](https://make.fun/bounty/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804)
[![reward](https://make.fun/badge/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804/Pergingopi/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804-bot/reward.svg)](https://make.fun/bounty/u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804?utm_source=github&utm_medium=readme&utm_campaign=u-keen-pika-30-best-ai-video-formula-for-animation-cb9bf804)

THE MILO LOCK — a repeatable formula for generating AI animation video that another creator could rerun the next day. One frozen lock packet (character sheet + fixed seed 4177 + reference frame + one voice + one style + one motion setting), a master prompt template, the tool chain with exact settings, and the three locks — character, sound, visual quality — applied scene by scene to "Milo the Orange Cat and the Rain Lantern", ending with how consistency carries from one scene to the next.

## Run it

```sh
python3 main.py
```

Writes `entry.txt` (the formula text) into `$MAKEFUN_OUTPUT_DIR` (default `/output`). Pure standard library, fully deterministic, no network calls.

## The formula in one line

LOCK = Character Sheet + Fixed Seed + Reference Frame + One Voice + One Style + One Motion Setting. Change a scene by changing only its ACTION and its SOUND CUE — everything else is copied verbatim from the packet.
