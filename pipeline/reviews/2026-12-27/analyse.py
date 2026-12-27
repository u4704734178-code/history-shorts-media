# Weekly review 2026-12-27 (week Mon 12-21 .. Sun 12-27). Input: raw Windsor pulls in this folder + pipeline/log.json.
import json, statistics as st, os
from datetime import datetime, timedelta, timezone, date
D = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(D + '../../') + '/'
log = json.load(open(R + 'log.json'))
life = {r['video']: r for r in json.load(open(D + 'raw_video_lifetime.json'))['data']}
daily = json.load(open(D + 'raw_video_daily.json'))['data']
ch = json.load(open(D + 'raw_channel.json'))
prev = json.load(open(R + 'reviews/2026-12-20/analysis.json'))
ROME = timezone(timedelta(hours=1))
WK = ('2026-12-21', '2026-12-27')

OBJ = {'peregrine-falcon': 'race car', 'tardigrade': 'spacesuit', 'archerfish': 'water gun', 'lyrebird-chainsaw': 'chainsaw',
       'chameleon-tongue': 'sports car (0-60)', 'cuttlefish-skin': 'TV screen', 'pistol-shrimp': 'gunshot',
       'woodpecker': 'jackhammer', 'bolas-spider': 'lasso', 'octopus-jar': 'jar'}
def fam(e):
    if e['niche'] == 'history': return 'history'
    if e['niche'] == 'everyday': return 'everyday question'
    if e['slug'] in OBJ: return 'ability + familiar object'
    if e['slug'] == 'electric-eel': return 'number-only'
    if e['slug'] in ('pigeon-missile-1943', 'wombat-cubes'): return 'other animal'
    return 'impossible ability (no object)'
def secs(s):
    h, m, x = map(int, s.split(':')); return h * 3600 + m * 60 + x
def wavg_pct(rows):
    ok = [r for r in rows if r['average_view_percentage'] is not None and r['average_view_percentage'] <= 150 and r['views']]
    w = sum(r['views'] for r in ok)
    return round(sum(r['average_view_percentage'] * r['views'] for r in ok) / w, 1) if w else None

an_last = max(r['date'] for r in daily)
vids = []
for e in log:
    l = life.get(e['video_id'] or '', {})
    pub = l.get('published_at') if l.get('privacy_status') == 'public' else None
    pr = datetime.fromisoformat(pub.replace('Z', '+00:00')).astimezone(ROME) if pub else None
    rows = sorted([r for r in daily if r['video'] == e['video_id']], key=lambda r: r['date'])
    first2 = None
    if pr:  # Analytics dates are Pacific: release day (Pacific) + next day
        pac = (pr.astimezone(timezone(timedelta(hours=-8)))).date()
        d0, d1 = pac.isoformat(), (pac + timedelta(days=1)).isoformat()
        first2 = sum(r['views'] for r in rows if r['date'] in (d0, d1)) if d1 <= an_last else None
    h = pr.hour if pr else None
    vids.append(dict(slug=e['slug'], id=e['video_id'], log_date=e['date'], log_slot=e['slot'], niche=e['niche'], hook=e['hook'], title=e['title'],
        question=e.get('question'), family=fam(e), object=OBJ.get(e['slug']), status=l.get('privacy_status') or e['status'],
        published_rome=pr.strftime('%Y-%m-%d %H:%M') if pr else None, weekday=pr.strftime('%a') if pr else None,
        actual_slot=None if not pr else ('18:00' if h == 18 and pr.minute < 15 else '23:00' if h == 23 and pr.minute < 15 else f'off-slot {pr.strftime("%H:%M")}'),
        length_s=secs(l['video_length']) if l.get('video_length') else e.get('duration_s'),
        views=l.get('video_view_count', 0), likes=l.get('video_like_count', 0), comments=l.get('video_comment_count', 0),
        an_views=sum(r['views'] for r in rows), an_minutes=sum(r['estimated_minutes_watched'] for r in rows),
        an_engaged=sum(r['engaged_views'] for r in rows), an_shares=sum(r['shares'] for r in rows),
        an_subs=sum(r['subscribers_gained'] for r in rows), pct_viewed=wavg_pct(rows), first2_views=first2,
        this_week=bool(pr and WK[0] <= pr.strftime('%Y-%m-%d') <= WK[1])))
pub = [v for v in vids if v['status'] == 'public']
for i, v in enumerate(sorted(pub, key=lambda x: -x['views']), 1): v['rank'] = i

# channel weeks (Analytics, Pacific dates)
def wk(lo, hi):
    rr = [r for r in ch['daily'] if lo <= r['date'] <= hi]; vr = [r for r in daily if lo <= r['date'] <= hi]
    return dict(range=f'{lo}..{hi}', days_with_data=len(rr), views=sum(r['views'] for r in rr), minutes=sum(r['estimated_minutes_watched'] for r in rr),
        subs_gained=sum(r['subscribers_gained_channel'] for r in rr), subs_lost=sum(r['subscribers_lost_channel'] for r in rr),
        likes=sum(r['likes'] for r in vr), shares=sum(r['shares'] for r in vr), comments=sum(r['comments'] for r in vr),
        published=[v['slug'] for v in pub if lo <= v['published_rome'][:10] <= hi])
weeks = {'wk50 12-07..12-13': wk('2026-12-07', '2026-12-13'), 'wk51 12-14..12-20': wk('2026-12-14', '2026-12-20'),
         'wk52 12-21..12-27': wk('2026-12-21', '2026-12-27')}
same_span = {'wk51 Mon-Thu 12-14..12-17': wk('2026-12-14', '2026-12-17'), 'wk52 Mon-Thu 12-21..12-24': wk('2026-12-21', '2026-12-24'),
             'wk50 Mon-Thu 12-07..12-10': wk('2026-12-07', '2026-12-10')}

# production funnel this week (log entries dated in the week)
made = [v for v in vids if WK[0] <= v['log_date'] <= WK[1]]
funnel = dict(made=len(made), public=len([v for v in made if v['status'] == 'public']),
    private=len([v for v in made if v['status'] == 'private']), not_uploaded=len([v for v in made if v['status'] not in ('public', 'private')]),
    by_niche={n: dict(made=len([v for v in made if v['niche'] == n]), public=len([v for v in made if v['niche'] == n and v['status'] == 'public'])) for n in ('animals', 'everyday')},
    backlog_ready=[dict(slug=v['slug'], id=v['id'], niche=v['niche'], status=v['status']) for v in vids if v['status'] in ('private', 'not_uploaded')])
pub_days = sorted(set(v['published_rome'][:10] for v in pub if WK[0] <= v['published_rome'][:10] <= WK[1]))
d0 = date.fromisoformat(WK[0]); days = [(d0 + timedelta(days=i)).isoformat() for i in range(7)]
funnel['days_with_new_public_video'] = len(pub_days); funnel['days_without'] = [d for d in days if d not in pub_days]

# release effect: channel daily views on days with a release that day (Rome date) vs no release that day or the day before
rel = set(v['published_rome'][:10] for v in pub)
on, off = [], []
for r in ch['daily']:
    if r['date'] < '2026-12-07': continue
    dprev = (date.fromisoformat(r['date']) - timedelta(days=1)).isoformat()
    (on if (r['date'] in rel or dprev in rel) else off).append(r['views'])
release_effect = dict(since='2026-12-07', days_release_or_next=len(on), median_views_release=st.median(on), days_no_release=len(off), median_views_no_release=st.median(off))
# share of views in first 2 Analytics days (videos with >=4 Analytics days after release)
shares2 = []
for v in pub:
    if v['first2_views'] is not None and v['an_views'] >= 20: shares2.append(v['first2_views'] / v['an_views'])
release_effect['median_share_first2days'] = round(100 * st.median(shares2), 1); release_effect['n_share'] = len(shares2)

# hook families (public)
fams = {}
for f in sorted(set(v['family'] for v in pub)):
    g = [v for v in pub if v['family'] == f]; p = [v['pct_viewed'] for v in g if v['pct_viewed'] is not None]
    fams[f] = dict(n=len(g), median_views=st.median([v['views'] for v in g]), median_pct=round(st.median(p), 1) if p else None, videos=[v['slug'] for v in g])
# object-hook videos ranked
objrank = sorted([dict(slug=v['slug'], object=v['object'], views=v['views'], first2=v['first2_views'], pct=v['pct_viewed'], published=v['published_rome'], slot=v['actual_slot'])
                  for v in pub if v['family'] == 'ability + familiar object'], key=lambda x: -x['views'])
# length (animals)
an = [v for v in pub if v['niche'] == 'animals']
def rank(a):
    s = sorted(range(len(a)), key=lambda i: a[i]); r = [0] * len(a)
    for k, i in enumerate(s): r[i] = k
    return r
def spear(a, b):
    ra, rb = rank(a), rank(b); n = len(a); return round(1 - 6 * sum((x - y) ** 2 for x, y in zip(ra, rb)) / (n * (n ** 2 - 1)), 2)
lb = {'<=48 s': [v for v in an if v['length_s'] <= 48], '49-52 s': [v for v in an if 48 < v['length_s'] <= 52], '>52 s': [v for v in an if v['length_s'] > 52]}
length = {k: dict(n=len(g), median_views=st.median([v['views'] for v in g]),
                  median_pct=round(st.median([v['pct_viewed'] for v in g if v['pct_viewed'] is not None]), 1)) for k, g in lb.items()}
corr = dict(n=len(an), length_vs_views=spear([v['length_s'] for v in an], [v['views'] for v in an]))
# slots (animals, actual publish time)
slots = {}
for v in an:
    k = v['actual_slot'] if v['actual_slot'] in ('18:00', '23:00') else 'off-slot'
    slots.setdefault(k, []).append(v['views'])
slots = {k: dict(n=len(g), median=st.median(g), mean=round(st.mean(g), 1), total=sum(g)) for k, g in slots.items()}
slot_this_week = [dict(slug=v['slug'], published=v['published_rome'], slot=v['actual_slot']) for v in pub if v['this_week']]
# question rule: videos with the viewer question (from 2026-12-11) that are public
q = [v for v in pub if v['log_date'] >= '2026-12-11']
question = dict(public_videos_with_question=len(q), comments=sum(v['comments'] for v in q), views=sum(v['views'] for v in q))

lifetime = dict(channel_view_count=ch['channel']['view_count'], sum_video_views=sum(v['views'] for v in vids), subscribers=ch['channel']['subscriber_count'],
    likes=sum(v['likes'] for v in vids), comments=sum(v['comments'] for v in vids), shares_analytics=sum(v['an_shares'] for v in vids),
    minutes_analytics=sum(r['estimated_minutes_watched'] for r in ch['daily']), public_videos=len(pub), videos_on_youtube=ch['channel']['video_count'])
lifetime['views_since_prev_review'] = lifetime['sum_video_views'] - prev['lifetime']['sum_video_views']
lifetime['channel_views_since_prev_review'] = lifetime['channel_view_count'] - prev['lifetime']['channel_view_count']
lifetime['likes_since_prev_review'] = lifetime['likes'] - prev['lifetime']['likes']
lifetime['likes_per_100'] = round(100 * lifetime['likes'] / lifetime['sum_video_views'], 1)
growth = sorted([dict(slug=v['slug'], now=v['views'], prev=next((p['life_views'] for p in prev['videos'] if p['id'] == v['id']), 0)) for v in vids], key=lambda x: -(x['now'] - x['prev']))
for g in growth: g['delta'] = g['now'] - g['prev']

out = dict(pulled_at='2026-12-27 ~20:45 Europe/Rome', analytics_last_day=an_last, analytics_missing=['2026-12-25', '2026-12-26', '2026-12-27'],
    lifetime=lifetime, weeks=weeks, same_span=same_span, funnel=funnel, release_effect=release_effect, families=fams, object_rank=objrank,
    length=length, corr=corr, slots=slots, slot_this_week=slot_this_week, question=question, growth=[g for g in growth if g['delta']],
    channel_daily=ch['daily'], videos=vids, speko_usd=round(ch.get('speko_usd', 0), 2))
json.dump(out, open(D + 'analysis.json', 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for k in ['analytics_last_day', 'lifetime', 'weeks', 'same_span', 'funnel', 'release_effect', 'families', 'object_rank', 'length', 'corr', 'slots', 'slot_this_week', 'question', 'growth']:
        print(k, json.dumps(out[k], ensure_ascii=False))
    for v in sorted(pub, key=lambda x: x['rank']):
        print(v['rank'], v['slug'], v['views'], v['likes'], v['length_s'], v['actual_slot'], v['weekday'], v['pct_viewed'], v['first2_views'], v['family'])
