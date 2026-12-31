# How to make an episode
Setup on a fresh machine: `bash engine/setup.sh`. Then, from the repo root, per episode:
1. Write `episodes/<slug>.json` (copy the shape of `episodes/alaska.json`).
2. `python3 engine/make.py episodes/<slug>.json tts` : voice; prints the duration. Aim 45-58 s (about 130-155 words, 8-10 scenes).
3. `... sheet` : one picture per scene in `work/<slug>/sheet.png`, plus overlap warnings. LOOK at it. Fix and repeat.
4. `... video` : full render, a few minutes. Give it a 10-minute timeout, one episode at a time.

## Episode fields
`slug title description tags palette voice music scenes` ; optional `center:[lon,lat]`, `speed` (1.2).
- palette: navy slate forest parchment plum. voice: am_michael am_fenrir af_heart bm_george bf_emma. music: semitones -4..5. Use a different palette for each of the day's five, and vary voices.
## Scene fields
- `text` narration and captions. `say` optional respelling for the voice (hard names, numbers).
- `tag` yellow box: a year or 1-2 words. `sub` optional short fact under it.
- `cam` [lon, lat, width_km]: the point sits at 40% of the height. Useful widths 400-9000.
- `borders` false for periods when modern borders did not exist.
- `colors` {country: red|blue|gold|green|purple|teal|grey}, `outline` [country]. Names as in Natural Earth (an unknown one prints suggestions). Split off as their own names: Alaska, Hawaii, Kaliningrad, Greenland, French Guiana, Canary Islands, Azores, Svalbard. Crimea is drawn as Ukraine.
- `areas` [{points:[[lon,lat],...], color}] rough historical extent, clipped to land. Say "roughly" or put APPROXIMATE in `sub`.
- `labels` [{name,lon,lat,size,water}], `cities` [{name,lon,lat,side:top|bottom|left|right}], `arrows` [{from,to,bend,color,delay}].
Keep an item identical in consecutive scenes and it stays on screen. Max about 4 names per scene, no overlaps, nothing under the caption zone (lower third).

## Script rules
- English. First sentence is a hook that states the surprising fact. One idea per scene. End with a payoff that links back to the hook.
- Vary the structure between episodes: question, countdown, journey, mystery, before/after. No repeated catchphrases.
- Every date, number, place and claim checked on the web in at least two independent reliable sources. Not certain: leave it out.
- Original wording. No quotes, no real people's likeness, no copied footage or music.
- History only: nothing about wars or territorial disputes that are going on now, current elections or living politicians. Civilian suffering is told soberly, with no jokes. Give both sides where historians or countries disagree.
- Titles must be true, under 70 characters, no ALL CAPS.
