# Daily History Short — Playbook

Channel: English-language history YouTube Shorts (9:16, 1080x1920, 30 fps, ~45–60 s).
Owner speaks Italian: every message to the owner is in **Italian**.
Two videos a day. Publish slots: **18:00** and **23:00 Europe/Rome** (noon and 5 pm New York). Each scheduled run says which slot it fills. A video goes public only after the owner says OK in that run's chat.

## Files
- `pipeline/render.py` — engine: background, fonts (Anton + Cardo), text helpers (`timg`, `block`, `pop`, `rise`, `wobble`), stick-figure dancer (`figure`), props, per-scene ffmpeg render.
- `pipeline/ep_2026_12_04_dancing_plague.py` — example episode: scene functions + `CUTS` timed to narration. Copy it to `ep_YYYY_MM_DD_slug.py` for a new episode.
- `pipeline/music_2026_12_04.py` — procedural score (drone, frame drum at 108 bpm, pipe tune, booms). Copy and re-time to the new cuts. Usage: `python3 music_X.py out.wav`.
- `pipeline/log.json` — every published episode (date, slug, topic, title, video_id, hook, format notes). Never repeat a topic.
- `pipeline/analytics.md` — running notes on what performs.
- `videos/` — final mp4s; the raw URL is what Windsor uploads from.

## Daily steps
1. **Metrics.** Windsor.ai for Social Media, connector `youtube`, account `153665`. Call `get_fields` first, then `get_data` for every video (views, watch time / average view duration or percentage, likes, comments, subscribers gained — use the field ids get_fields gives). Append findings to `analytics.md`: which hooks, topics, lengths and visual formats win. With fewer than ~5 videos, say the data is too thin and rely on judgment.
2. **Topic.** A surprising, true, lesser-known history story with a strong 2-second hook, not already in `log.json`. Favour what the analytics say works. Vary era and region, and do not repeat the theme of the other slot's video of the same day.
3. **Research.** WebSearch 2–4 reputable sources. Hedge anything disputed ("reportedly", "as many as"). No invented quotes or figures.
4. **Script.** 110–140 words of English narration, 7–9 beats, hook first, payoff/twist, end with "Follow for a forgotten story, every day." Write numbers as words for the voice ("fifteen eighteen").
5. **Voice.** Speko `audio.synthesize`: `{"text": ..., "intent": {"language": "en-US", "optimizeFor": "accuracy"}, "voice": "English_expressive_narrator", "model": "speech-2.8-hd", "constraints": {"allowedProviders": {"tts": ["minimax"]}}}`. The wav is saved locally (path in the result). Then `audio.transcribe` on the download URL with `word_timestamps: true` (+ keywords for names). Also `ffmpeg -af silencedetect=noise=-38dB:d=0.35` for pauses. Credit check: `credits.balance.get` (~$0.08 per video); if under $0.50, tell the owner.
6. **Visuals.** New episode file. Put scene cuts in narration pauses, make each on-screen text land on its spoken word. Keep the house style (dark parchment, cream/gold/red, Anton + Cardo, gold frame) but **change the visual devices every day** (maps drawn with shapes, timelines, counters, silhouettes of objects, split cards, before/after…) — YouTube demonetises template-identical "inauthentic" channels. Safe area: text between y≈280 and y≈1500, centre x=520, max width ~800 px. Render stills of the busiest moments, look at them, fix overlaps, then render scenes (`xargs -P2`), concat with `-c copy`.
7. **Mix.** Voice + ducked music, YouTube loudness:
   ```
   ffmpeg -i narration.wav -i music.wav -filter_complex "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=120,apad=whole_dur=DUR,asplit=2[v][key];[1:a]volume=0.55[m];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350:makeup=1[md];[v][md]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[out]" -map "[out]" -ar 48000 -t DUR mix.wav
   ffmpeg -i video_only.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
   ```
8. **Host.** Copy to `videos/YYYY-MM-DD-slug.mp4`, commit, push to `main`.
9. **Upload private.** Windsor `execute_action` `upload_video` on account `153665`: `video_url` = `https://raw.githubusercontent.com/u4704734178-code/history-shorts-media/main/videos/<file>`, title (≤100 chars, ends with `#history #shorts`), description with hashtags, 6–8 tags, `category_id` "27", `made_for_kids` false, `privacy_status` "private", **no publish_at**.
   **Fallback when Windsor's daily upload capacity is used up** (owner rule, 2026-12-07): upload the same file with **Zapier** → YouTube "Upload Video" (`youtube_upload_video`; connected account = channel AboutThings, `UCjS1fqjFZBeN9gfTCAAK7Lw`, the same channel as Windsor 153665). Params: `video` = the same raw GitHub URL, same title, description and tags, `category_id` Education (27), `made_for_kids` false, `privacy_status` "private", **no publish_at** (Zapier only schedules for YouTube Partner channels). Then continue normally: the owner's OK and the scheduling still go through Windsor `update_video_details` (separate from the upload cap). Log `"uploaded_via": "zapier"`. Try Zapier only after Windsor refuses, and never upload the same video twice.
10. **Log first.** Right after the upload, add the episode to `log.json` with `slot` ("18:00" or "23:00") and `status` "private", commit and push, so the other daily run never picks the same topic.
11. **Ask the owner (Italian).** Send the mp4 with SendUserFile, plus topic, title, YouTube link, one line on what the analytics suggested. Ask: "Rispondi ok per pubblicarlo alle <slot>." Only after an explicit OK: `update_video_details` with `publish_at` = today at the run's slot, Europe/Rome (e.g. `2026-12-05T23:00:00+01:00`; mind summer time). If the OK comes after the slot, ask whether to publish at the next free slot.
12. **Log.** Set the entry's `status` to "scheduled" and `published_at`, commit, push (re-pull first: the other run may have pushed).

Never make a video public without the owner's OK in that session.

## Owner overrides (dated) — check before step 2
- **From 2026-12-11 onward (owner OK to the weekly review, 2026-12-11): these four rules replace the matching parts of the steps below and of the animal-facts override.**
  1. **Length 40–50 s, hard cap 52 s** (replaces "~45–60 s"). Mechanism/explanation by ~20 s. Cut the script until the final mix is inside 40–50 s; if a render runs over 52 s, trim beats and re-voice before uploading. Reason: week 1, videos under 52 s held 49% avg view vs 26% for longer ones.
  2. **Viewer question before the CTA.** One short line right before "Follow for a fact that sounds made up, every day.", e.g. "Would you rather have this power?" or "Which animal should be next?" (vary it). Put the same question as the first line of the YouTube description. Windsor has no action to post or pin a top-level comment, so in step 11 remind the owner to pin a comment with that question. Reason: 0 comments and 0 shares in week 1.
  3. **Hook template: "This animal can …"** (or "This <animal> can …") + one physical ability you can see on screen: weapon, speed, force, transformation, survival. No animals-in-history stories and no "gross"/poop themes.
  4. **Slots unchanged**, but the day's strongest weapon/ability topic goes to 18:00 and the survival/record topic to 23:00. Publish exactly at the slot, never later.
- **From 2026-12-07, 23:00 slot, onward (permanent until the owner says otherwise): the channel becomes ANIMAL FACTS — no history.** Owner, 2026-12-07 ~13:05 Rome: the videos should be only about animals and their peculiarities, simpler, to reach a wider audience. This replaces every "history" instruction below (step 2, step 4 CTA, titles, tags).
  - Topic: one surprising, true animal peculiarity per video (an ability, a body feature, a behaviour, a record). Not a history story: no wars, inventions, famous people or historical events, and dates/years only if the fact truly needs them.
  - Simple and broad: plain everyday English, short sentences, one main fact explained clearly and then 2–3 surprising details or a twist about the same animal. Prefer animals people know or can picture (octopus, cat, crow, elephant, mantis shrimp…), and mix animal groups across videos (mammals, birds, fish, insects, reptiles, ocean life). The two videos of the same day must be different animals and different kinds of fact. Never repeat an animal already in log.json (done so far: pigeon, Greenland shark).
  - Accuracy rules unchanged: 2–4 reputable sources (zoology/natural-history bodies, peer-reviewed or major science outlets), hedge anything uncertain, no invented numbers.
  - Hook: the absurd-but-true one-line premise style that wins on this channel ("This animal can…", "There's a fish that…").
  - Keep the house look, voice, length (~45–60 s) and on-screen-text sync; draw the animal with simple shapes or silhouettes (no copied artwork or characters), and keep changing the visual devices every day.
  - CTA: "Follow for a fact that sounds made up, every day." Titles end with `#animals #shorts`; hashtags/tags: #animals #animalfacts #nature #shorts (no #history). `category_id` stays "27", `made_for_kids` false.
  - In log.json set `"niche": "animals"`.
- **2026-12-06, both slots (18:00 and 23:00): ANIMAL FUN FACTS test**, asked by the owner to see how many views the niche gets.
  - Topic: one surprising, true animal fact per video (behaviour, biology, record-breaking ability). The two videos must cover different animals and different kinds of fact. Accuracy rules unchanged: check 2–4 reputable sources (zoology/natural-history bodies, peer-reviewed or major science outlets), hedge anything uncertain.
  - Keep the house look, voice, length and on-screen-text sync; draw the animal with simple shapes or silhouettes (no copied artwork or characters).
  - Swap the history CTA for: "Follow for a fact that sounds made up, every day." Hashtags/tags: #animals #animalfacts #nature #shorts (no #history).
  - In log.json add `"niche": "animals"` (history episodes count as `"niche": "history"`) so the weekly review can compare them.
  - From 2026-12-07 go back to history unless the owner says otherwise. (Superseded: the owner moved the channel to animal facts from the 2026-12-07 23:00 slot, see above.)

## Owner directives (read every run)
- **From 2026-12-23 to 2027-01-04 included (owner, 2026-12-23 ~13:55 Rome): TWO videos a day, 18:00 and 23:00 Europe/Rome.** The 18:00 run is back on for this period only. The strongest topic of the day still goes to 23:00; the 18:00 video takes a different animal and a different kind of fact. From 2027-01-05 back to ONE video a day at 23:00 (the 18:00 run turns itself off).
- **From 2026-12-19 (owner, 2026-12-18 ~17:50 Rome): ONE video a day, at 23:00 Europe/Rome.** The 18:00 slot is off (its scheduled task is disabled) to save plan limits. Only the evening run produces videos. Override 4's "strongest topic to 18:00" no longer applies: the single daily video always gets the strongest topic.
  - Owner decision on the 2026-12-18 weekly proposals: approved "strongest topic at 23:00" (above). NOT approved: making the familiar-object hook mandatory, and the binary-choice viewer question — keep override 2 and 3 as they are (the familiar-object hook stays allowed as one option, not a rule).
  - 2026-12-18: the ready chameleon video (51ocgFQ06LI) is scheduled for 23:00 tonight; no new video is made today.
- **Slots never move.** Every new video goes to its own slot, 18:00 or 23:00 Europe/Rome, even when an earlier video was late or published by hand at another time.
- **Theme of the day — 2026-12-06: ANIMALS.** Both of today's videos (18:00 and 23:00) must be true history stories centred on animals. Keep them different from each other: another animal, era and region. The owner sets daily themes: when the owner names one, write it here with the date and follow it on that day.
