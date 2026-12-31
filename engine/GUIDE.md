# How to make an episode
Setup on a fresh machine: `bash engine/setup.sh`. Then, from the repo root, per episode:
1. Write `episodes/<slug>.json` (copy the shape of `episodes/alaska.json`).
2. `python3 engine/make.py episodes/<slug>.json tts` : voice; prints the duration. Aim 45-58 s (about 130-155 words, 8-10 scenes).
3. `... sheet` : one picture per scene in `work/<slug>/sheet.png`, plus overlap warnings. LOOK at it. Fix and repeat.
4. `... video` : full render, a few minutes. Give it a 10-minute timeout, one episode at a time.

## Daily upload limit (this overrides the number 5)
Windsor's free trial allows 1 YouTube upload a day (counter resets at midnight Pacific time); paid plans allow up to 100. Call Windsor's get_current_user first. If is_paid is false, make and upload only 1 new episode, and tell the user why. If it is true, make 5.

## Episode fields
`slug title description tags palette voice music scenes` ; optional `center:[lon,lat]`, `speed` (1.2).
- palette: navy slate forest parchment plum. voice: am_michael am_fenrir af_heart bm_george bf_emma. music: semitones -4..5. Use a different palette for each of the day's five.
## Scene fields
- `text` narration and captions. `say` optional respelling for the voice (hard names, numbers).
- `tag` yellow box: a year or 1-2 words. `sub` optional short fact under it.
- `cam` [lon, lat, width_km]: the point sits at 40% of the height. Useful widths 400-9000.
- `borders` false for periods when modern borders did not exist.
- `colors` {country: red|blue|gold|green|purple|teal|grey}, `outline` [country]. Names as in Natural Earth (an unknown one prints suggestions). Split off as their own names: Alaska, Hawaii, Kaliningrad, Greenland, French Guiana, Canary Islands, Azores, Svalbard. Crimea is drawn as Ukraine.
- `areas` [{points:[[lon,lat],...], color}] rough historical extent, clipped to land. Say "roughly" or put APPROXIMATE in `sub`.
- `labels` [{name,lon,lat,size,water}], `cities` [{name,lon,lat,side:top|bottom|left|right}], `arrows` [{from,to,bend,color,delay}].
Keep an item identical in consecutive scenes and it stays on screen. Max about 4 names per scene, no overlaps, nothing under the caption zone (lower third).

## Voice
Default voice `af_heart`, speed 1.12 (sounds more natural than 1.2), for every episode unless the user picked another. Write for the ear: contractions, short sentences, an exclamation mark in `say` where a joke needs energy. Spell years and decimals out in `say`.

## Script rules
- American English for a US audience: US spelling, miles and dollars, references Americans get.
- Tone: a funny friend telling the story at a bar, not a teacher. Sarcasm, cheeky comparisons, blunt summaries ("they split up because they couldn't stand each other's crap"). A joke in most scenes.
- Swearing is welcome in moderation (ass, damn, hell, crap, screw it, pissed off), 2-4 per video, never in the title, description, tags or first two sentences, because YouTube can limit ads. No f-word.
- Roast kings, governments, empires, generals and dumb decisions. Never insult a people, ethnicity, religion, sex or other group, and never joke about victims of massacres, slavery, famine or genocide: choose a topic that suits comedy.
- The jokes must not change the facts, and an obvious exaggeration must read as a joke.
- First sentence is a hook that states the surprising fact. One idea per scene. The last line pays off the hook with a joke.
- Vary the structure between episodes and never reuse a joke.
- Every date, number, place and claim checked on the web in at least two independent reliable sources. Not certain: leave it out.
- Original wording. No quotes, no copied footage or music.
- History only: nothing about wars or territorial disputes that are going on now, current elections or living politicians.
- Titles: true, funny, under 70 characters, no ALL CAPS.
- Description: 1-2 cheeky sentences, then #usa #history #shorts and 3-4 hashtags specific to the topic (#ushistory only if it is US history).
- At least 2 of the day's 5 have a link to the United States.
