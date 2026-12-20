# Builds the dashboard datasets from analysis.json (made by analyse.py from the raw Windsor pulls + log.json).
import json, os, statistics as st
D=os.path.dirname(os.path.abspath(__file__))+'/'
A=json.load(open(D+'analysis.json'))
code=open(os.path.abspath(__file__)).read()
code_a=open(D+'analyse.py').read()
meta=[{"label":"analyse.py","value":code_a,"type":"code","lang":"python"},{"label":"build_datasets.py","value":code,"type":"code","lang":"python"},
      {"label":"Input","value":"Windsor.ai youtube account 153665 (raw_video_daily.json, raw_video_lifetime.json, raw_channel.json), pipeline/log.json; pulled 2026-12-20 ~20:40 Rome; YouTube Analytics rows up to 2026-12-16"}]
NAMES={'dancing-plague-1518':'Dancing Plague 1518','molasses-flood-1919':'Molasses Flood 1919','cadaver-synod-897':'Cadaver Synod 897','pigeon-missile-1943':'Pigeon missile','greenland-shark':'Greenland shark','prague-defenestration-1618':'Defenestration 1618','wombat-cubes':'Wombat cubes','mantis-shrimp-punch':'Mantis shrimp','wood-frog-freeze':'Wood frog','horned-lizard-blood':'Horned lizard','lyrebird-chainsaw':'Lyrebird','immortal-jellyfish':'Immortal jellyfish','bombardier-beetle':'Bombardier beetle','electric-eel':'Electric eel','peregrine-falcon':'Peregrine falcon','archerfish':'Archerfish','tardigrade':'Tardigrade','chameleon-tongue':'Chameleon','cuttlefish-skin':'Cuttlefish','pistol-shrimp':'Pistol shrimp'}
fd={f['slug']:f for f in A['firstday']}
rows=[]
for v in sorted(A['videos'],key=lambda x:-(x['life_views'] or 0)):
    pr=v['published_rome']
    rows.append(dict(video=NAMES[v['slug']],video_id=v['id'],rank=v.get('rank'),status=v['privacy'],published_rome=pr,weekday=v['weekday'],
      slot=v.get('actual_slot') or ('private, awaiting OK' if v['privacy']!='public' else None),length_s=v['length_s'],niche=v['niche'],hook_family=v['family'],
      hook=v['hook'],object=v['object'],views=v['life_views'],likes=v['life_likes'],comments=v['life_comments'],
      pct_viewed=v['an_pct'],this_week=bool(pr and '2026-12-14'<=pr[:10]<='2026-12-20') or v['slug']=='pistol-shrimp',
      first_day_views=fd.get(v['slug'],{}).get('views'),first_day_hours=fd.get(v['slug'],{}).get('hours')))
json.dump({"rows":rows,"meta":meta},open(D+'ds_videos.json','w'),ensure_ascii=False,indent=0)
newv={}
for v in A['videos']:
    if v['published_rome']: newv[v['published_rome'][:10]]=newv.get(v['published_rome'][:10],0)+1
daily=[dict(date=r['date'],views=r['views'],minutes=r['estimated_minutes_watched'],subs_gained=r['subscribers_gained_channel'],subs_lost=r['subscribers_lost_channel'],new_videos_rome=newv.get(r['date'],0)) for r in A['channel_daily']]
for d in ['2026-12-17','2026-12-18','2026-12-19','2026-12-20']:
    daily.append(dict(date=d,views=None,minutes=None,subs_gained=None,subs_lost=None,new_videos_rome=newv.get(d,0)))
json.dump({"rows":daily,"meta":meta},open(D+'ds_daily.json','w'),indent=0)
weeks=[]
for k,w in A['weeks'].items():
    weeks.append(dict(week=k,days_with_analytics=w['days_with_data'],views=w['views'],minutes=w['minutes'],likes=w['likes'],shares=w['shares'],comments=w['comments'],subs_gained=w['subs_gained'],subs_lost=w['subs_lost'],videos_published=len(w['published']),
      published_views_lifetime=sum(v['life_views'] for v in A['videos'] if v['slug'] in w['published'])))
json.dump({"rows":weeks,"meta":meta},open(D+'ds_weeks.json','w'),indent=0)
groups=[]
for f,g in A['families'].items(): groups.append(dict(kind='hook',group=f,n=g['n'],median_views=g['median_views'],median_pct=g['median_pct']))
for s,g in A['slots'].items(): groups.append(dict(kind='slot',group=s,n=g['n'],median_views=g['median'],median_pct=None))
an=[v for v in A['videos'] if v['niche']=='animals' and v['privacy']=='public']
for k,g in A['length_buckets'].items():
    p=[v['an_pct'] for v in an if v['an_pct'] is not None and ((k=='<=48 s' and v['length_s']<=48) or (k=='49-52 s' and 48<v['length_s']<=52) or (k=='>52 s' and v['length_s']>52))]
    groups.append(dict(kind='length',group=k,n=g['n'],median_views=g['median_views'],median_pct=round(st.median(p),1) if p else None))
json.dump({"rows":groups,"meta":meta},open(D+'ds_groups.json','w'),indent=0)
L=A['lifetime']
k=dict(channel_views=L['channel_view_count'],sum_video_views=L['sum_video_views'],subscribers=L['subscribers'],likes=L['likes'],comments=L['comments'],shares=L['shares_analytics'],
  public_videos=L['public_videos'],views_since_prev_review=L['sum_video_views']-2774,likes_since_prev_review=L['likes_since_prev_review'],
  analytics_last_day=A['analytics_last_day'],spearman_length_views=A['corr']['length_vs_views'],spearman_n=A['corr']['n'],speko_usd=round(A['speko']['balanceUsd'],2))
json.dump({"rows":[k],"meta":meta},open(D+'ds_kpis.json','w'),indent=0)
print(json.dumps(k)); print(json.dumps(groups)); print(json.dumps(weeks))
print([ (r['video'],r['views'],r['slot'],r['this_week']) for r in rows if r['this_week']])
