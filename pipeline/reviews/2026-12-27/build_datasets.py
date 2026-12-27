# Builds the dashboard datasets from analysis.json (made by analyse.py from the raw Windsor pulls + log.json).
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
A = json.load(open(D + 'analysis.json'))
meta = [{"label": "analyse.py", "value": open(D + 'analyse.py').read(), "type": "code", "lang": "python"},
        {"label": "build_datasets.py", "value": open(os.path.abspath(__file__)).read(), "type": "code", "lang": "python"},
        {"label": "Input", "value": "Windsor.ai youtube account 153665 (raw_video_daily.json, raw_video_lifetime.json, raw_channel.json) + pipeline/log.json; pulled 2026-12-27 ~20:45 Rome; YouTube Analytics rows up to 2026-12-24"}]
NAMES = {'dancing-plague-1518': 'Dancing Plague 1518', 'molasses-flood-1919': 'Molasses Flood 1919', 'cadaver-synod-897': 'Cadaver Synod 897',
 'pigeon-missile-1943': 'Pigeon missile', 'greenland-shark': 'Greenland shark', 'prague-defenestration-1618': 'Defenestration 1618',
 'wombat-cubes': 'Wombat cubes', 'mantis-shrimp-punch': 'Mantis shrimp', 'wood-frog-freeze': 'Wood frog', 'horned-lizard-blood': 'Horned lizard',
 'lyrebird-chainsaw': 'Lyrebird', 'immortal-jellyfish': 'Immortal jellyfish', 'bombardier-beetle': 'Bombardier beetle', 'electric-eel': 'Electric eel',
 'peregrine-falcon': 'Peregrine falcon', 'archerfish': 'Archerfish', 'tardigrade': 'Tardigrade', 'chameleon-tongue': 'Chameleon', 'cuttlefish-skin': 'Cuttlefish',
 'pistol-shrimp': 'Pistol shrimp', 'woodpecker': 'Woodpecker', 'bolas-spider': 'Bolas spider', 'onion-tears': 'Onion tears (everyday)',
 'octopus-jar': 'Octopus jar', 'wrinkly-fingers': 'Wrinkly fingers (everyday)', 'pen-cap-hole': 'Pen cap hole (everyday)',
 'bread-fridge': 'Bread in fridge (everyday)', 'tickle-yourself': 'Tickle yourself (everyday)'}
def dump(name, rows): json.dump({"rows": rows, "meta": meta}, open(D + name, 'w'), ensure_ascii=False, indent=0)

rows = []
for v in sorted(A['videos'], key=lambda x: (x.get('rank') or 99, x['log_date'])):
    st = v['status']
    rows.append(dict(video=NAMES[v['slug']], video_id=v['id'] or '', rank=v.get('rank'), status=st if st in ('public', 'private') else 'non caricato',
        published_rome=v['published_rome'], made_for=f"{v['log_date']} {v['log_slot']}", slot=v['actual_slot'] or ('in attesa di OK' if st == 'private' else 'non caricato'),
        length_s=v['length_s'], niche=v['niche'], hook_family=v['family'], object=v['object'], hook=v['hook'], views=v['views'], likes=v['likes'],
        comments=v['comments'], pct_viewed=v['pct_viewed'], first2_views=v['first2_views'], this_week=v['this_week']))
dump('ds_videos.json', rows)

newv = {}
for v in A['videos']:
    if v['published_rome']: newv[v['published_rome'][:10]] = newv.get(v['published_rome'][:10], 0) + 1
daily = [dict(date=r['date'], views=r['views'], minutes=r['estimated_minutes_watched'], new_public_videos_rome=newv.get(r['date'], 0)) for r in A['channel_daily'] if r['date'] >= '2026-12-07']
dump('ds_daily.json', daily)

weeks = []
for k, w in list(A['weeks'].items()) + list(A['same_span'].items()):
    weeks.append(dict(week=k, days_with_analytics=w['days_with_data'], views=w['views'], minutes=w['minutes'], likes=w['likes'], shares=w['shares'],
        comments=w['comments'], subs_gained=w['subs_gained'], videos_published=len(w['published']),
        views_per_day=round(w['views'] / w['days_with_data'], 1) if w['days_with_data'] else None))
dump('ds_weeks.json', weeks)

groups = []
for f, g in A['families'].items(): groups.append(dict(key='hook|' + f, kind='hook', group=f, n=g['n'], median_views=g['median_views'], median_pct=g['median_pct']))
for k, g in A['length'].items(): groups.append(dict(key='length|' + k, kind='length', group=k, n=g['n'], median_views=g['median_views'], median_pct=g['median_pct']))
for k, g in A['slots'].items(): groups.append(dict(key='slot|' + k, kind='slot', group=k, n=g['n'], median_views=g['median'], median_pct=None))
dump('ds_groups.json', groups)

L, F, RE, Q = A['lifetime'], A['funnel'], A['release_effect'], A['question']
w52 = A['weeks']['wk52 12-21..12-27']
k = dict(channel_views=L['channel_view_count'], views_since_prev_review=L['channel_views_since_prev_review'], subscribers=L['subscribers'],
    likes=L['likes'], likes_since_prev_review=L['likes_since_prev_review'], comments=L['comments'], shares=L['shares_analytics'], public_videos=L['public_videos'],
    week_views=w52['views'], week_minutes=w52['minutes'], week_days_with_analytics=w52['days_with_data'],
    made_this_week=F['made'], public_of_made=F['public'], private_waiting=F['private'], not_uploaded=F['not_uploaded'],
    everyday_made=F['by_niche']['everyday']['made'], everyday_public=F['by_niche']['everyday']['public'],
    days_with_new_public_video=F['days_with_new_public_video'], backlog_ready=len(F['backlog_ready']),
    median_views_release_days=RE['median_views_release'], median_views_no_release_days=RE['median_views_no_release'], n_no_release_days=RE['days_no_release'],
    share_first2days=RE['median_share_first2days'], n_share=RE['n_share'],
    question_videos=Q['public_videos_with_question'], question_comments=Q['comments'], question_views=Q['views'],
    analytics_last_day=A['analytics_last_day'], speko_usd=round(A['speko_usd'], 2), speko_videos_left=int(A['speko_usd'] / 0.08))
dump('ds_kpis.json', [k])
print(json.dumps(k)); print(len(rows), len(daily), len(weeks), len(groups))
