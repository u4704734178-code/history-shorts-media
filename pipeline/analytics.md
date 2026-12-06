# Analytics notes

## 2026-12-04
- First video (Dancing Plague 1518) scheduled for 18:00. No data yet.
- Hypotheses to test: strong number-led hooks; on-screen text synced to the voice; 45–55 s length.

## 2026-12-05
- Owner decision: two videos a day from today, 18:00 and 23:00 Europe/Rome. The weekly review should compare the two slots.

## 2026-12-05 (18:00 run)
- Windsor youtube, account 153665. Analytics report (views, avg view %, likes, subs per video, last 7 days) returned **0 rows**: YouTube Analytics lags ~24-48 h, so the 1518 video (public since 2026-12-04 18:00) has no analytics rows yet.
- Data API lifetime counts for f34RlKZeXeI (Dancing Plague 1518): **252 views, 8 likes** (~3.2% like/view) in ~19 h. Channel: 1 subscriber.
- One video only: data too thin to rank hooks/topics/lengths. Judgment call: keep the number-led, shock-first hook ("In 1919, a wave of molasses killed 21 people") that seems to have worked, and switch era/region (USA, 20th c.) and visual devices.
- Today's 18:00: Great Molasses Flood (59.2 s, a bit longer than 52 s). Compare retention vs 1518 once analytics land.

## 2026-12-05 (23:00 run)
- Windsor youtube get_data failed: **Windsor's daily YouTube API quota used up** (resets midnight Pacific = 09:00 Rome). No new metrics this run.
- Judgment call (data still too thin): kept the number-led shock hook ("In 897, a pope put a corpse on trial"), switched era/region/theme (medieval Rome, church politics/macabre vs. 1919 US industrial disaster), shorter cut: 49.3 s.
- Upload also blocked (Windsor YouTube upload capacity used up). Episode logged as upload_pending.
- Retry after the owner's reply succeeded: uploaded as private, video_id I78G7oDEZtY (upload capacity was available again before the 09:00 reset).

## 2026-12-05 (owner, 20:25)
- Owner asked for a one-day niche test: on 2026-12-06 both videos are animal fun facts (see PLAYBOOK overrides). The weekly review should compare animals vs history views/retention, keeping in mind it is 2 videos vs many and the channel's audience so far is history.

## 2026-12-06 (18:00 run)
- Windsor youtube, account 153665. Analytics report (views, engaged views, avg view %, likes, subs per video, 2026-12-01..06) still returns **0 rows** (YouTube Analytics lag).
- Data API lifetime counts at ~12:30 Rome: Dancing Plague 1518 **273 views / 8 likes** (~44 h); Cadaver Synod 897 **202 views / 6 likes** in ~8 h (published by hand at 04:13); Molasses Flood 1919 **11 views / 1 like** in ~19 h. Channel: 2 subscribers.
- Read: the two weird, shock-first "unbelievable act" hooks (dancing city, corpse on trial) take off; the disaster/number hook (molasses, 21 dead) stalled. Possibly the Shorts feed simply didn't test molasses widely; with 3 videos this is a hint, not a rule. Leaning: absurd-but-true premise in the first line beats a death-toll hook.
- Today's 18:00 (animal day): Project Pigeon, hook "America funded a missile steered by pigeons" (absurd-premise hook, per the above). 55.6 s.

## 2026-12-06 (23:00 run)
- Windsor youtube, account 153665. Analytics report (views, engaged views, avg view %, likes, comments, shares, subs per video, 2026-12-01..06) still **0 rows** (YouTube Analytics lag).
- Data API lifetime counts at ~19:15 Rome: Dancing Plague 1518 **280 views / 8 likes**; Cadaver Synod 897 **207 / 8** (~15 h); Molasses Flood 1919 **12 / 2**; Project Pigeon (animals, public since 18:00) **3 / 1** after ~1 h 15 min. Channel: 2 subscribers.
- Cadaver Synod has stalled since this morning (202 -> 207): the Shorts feed seems to give each video one early push; the two weird-premise history hooks got it, molasses did not. Too early to judge the pigeon video.
- Judgment call: kept the absurd-but-true, one-line premise hook ("There may be sharks alive today that were born before the United States existed"), hedged with "may". Animal override day: Greenland shark lifespan (biology fact) vs. the 18:00 pigeon (trained behaviour, WWII USA). 50.4 s.
- Upload blocked again: Windsor's daily YouTube upload capacity used up (same as 2026-12-05 23:00). Pattern: the evening upload hits the cap after the midday upload + its schedule/update calls.
