import json, statistics as st, sys
from datetime import datetime, timedelta, timezone
R='/home/claude/history-shorts-media/pipeline/'
D=R+'reviews/2026-12-20/'
log=json.load(open(R+'log.json'))
life={r['video']:r for r in json.load(open(D+'raw_video_lifetime.json'))['data']}
daily=json.load(open(D+'raw_video_daily.json'))['data']
ch=json.load(open(D+'raw_channel.json'))
ROME=timezone(timedelta(hours=1))
OBJ={'peregrine-falcon':'race car','tardigrade':'spacesuit','archerfish':'water gun','lyrebird-chainsaw':'chainsaw','chameleon-tongue':'sports car (0-60)','cuttlefish-skin':'TV screen','pistol-shrimp':'gunshot'}
def fam(e):
    if e['niche']=='history': return 'history'
    if e['slug'] in OBJ: return 'ability + familiar object'
    if e['slug']=='electric-eel': return 'number-only'
    if e['slug'] in ('pigeon-missile-1943','wombat-cubes'): return 'other animal'
    return 'impossible ability (no object)'
def secs(s):
    h,m,x=map(int,s.split(':')); return h*3600+m*60+x
vids=[]
for e in log:
    l=life.get(e['video_id'],{})
    pub=l.get('published_at')
    pr=datetime.fromisoformat(pub.replace('Z','+00:00')).astimezone(ROME) if pub else None
    rows=[r for r in daily if r['video']==e['video_id']]
    v=sum(r['views'] for r in rows); m=sum(r['estimated_minutes_watched'] for r in rows)
    ok=[r for r in rows if r['average_view_percentage'] is not None and r['average_view_percentage']<=150]
    pct=round(sum(r['average_view_percentage']*r['views'] for r in ok)/sum(r['views'] for r in ok),1) if ok and sum(r['views'] for r in ok) else None
    vids.append(dict(slug=e['slug'],id=e['video_id'],date=e['date'],slot=e['slot'],niche=e['niche'],hook=e['hook'],title=e['title'],
      family=fam(e),object=OBJ.get(e['slug']),
      privacy=l.get('privacy_status'),published_rome=pr.strftime('%Y-%m-%d %H:%M') if pr else None,
      weekday=pr.strftime('%a') if pr else None,hour=pr.hour if pr else None,
      length_s=secs(l['video_length']) if l.get('video_length') else e.get('duration_s'),
      life_views=l.get('video_view_count',0),life_likes=l.get('video_like_count',0),life_comments=l.get('video_comment_count',0),
      an_views=v,an_minutes=m,an_engaged=sum(r['engaged_views'] for r in rows),an_shares=sum(r['shares'] for r in rows),
      an_subs=sum(r['subscribers_gained'] for r in rows),an_pct=pct,an_days=len(rows)))
pub=[x for x in vids if x['privacy']=='public']
# calendar weeks (Analytics = Pacific dates)
def wk(lo,hi):
    rr=[r for r in ch['daily'] if lo<=r['date']<=hi]; vr=[r for r in daily if lo<=r['date']<=hi]
    return dict(range=f'{lo}..{hi}',days_with_data=len(rr),views=sum(r['views'] for r in rr),minutes=sum(r['estimated_minutes_watched'] for r in rr),
      subs_gained=sum(r['subscribers_gained_channel'] for r in rr),subs_lost=sum(r['subscribers_lost_channel'] for r in rr),
      likes=sum(r['likes'] for r in vr),shares=sum(r['shares'] for r in vr),comments=sum(r['comments'] for r in vr),engaged=sum(r['engaged_views'] for r in vr))
weeks={'wk49 (Thu 12-04..Sun 12-06)':wk('2026-12-04','2026-12-06'),'wk50 (12-07..12-13)':wk('2026-12-07','2026-12-13'),'wk51 (12-14..12-20)':wk('2026-12-14','2026-12-20')}
def pubwk(lo,hi): return [x['slug'] for x in pub if lo<=x['published_rome'][:10]<=hi]
weeks['wk49 (Thu 12-04..Sun 12-06)']['published']=pubwk('2026-12-04','2026-12-06')
weeks['wk50 (12-07..12-13)']['published']=pubwk('2026-12-07','2026-12-13')
weeks['wk51 (12-14..12-20)']['published']=pubwk('2026-12-14','2026-12-20')
ranking=sorted(pub,key=lambda x:-x['life_views'])
for i,x in enumerate(ranking,1): x['rank']=i
fams={}
for f in sorted(set(x['family'] for x in pub)):
    g=[x for x in pub if x['family']==f]; p=[x['an_pct'] for x in g if x['an_pct'] is not None]
    fams[f]=dict(n=len(g),median_views=st.median([x['life_views'] for x in g]),median_pct=round(st.median(p),1) if p else None,videos=[x['slug'] for x in g])
def rank(a):
    s=sorted(range(len(a)),key=lambda i:a[i]); r=[0]*len(a)
    for k,i in enumerate(s): r[i]=k
    return r
def spear(a,b):
    ra,rb=rank(a),rank(b); n=len(a); return round(1-6*sum((x-y)**2 for x,y in zip(ra,rb))/(n*(n**2-1)),2)
an=[x for x in pub if x['niche']=='animals']
corr=dict(n=len(an),length_vs_views=spear([x['length_s'] for x in an],[x['life_views'] for x in an]))
anp=[x for x in an if x['an_pct'] is not None]
corr['length_vs_pct']=spear([x['length_s'] for x in anp],[x['an_pct'] for x in anp]); corr['n_pct']=len(anp)
lb={'<=48 s':[x for x in an if x['length_s']<=48],'49-52 s':[x for x in an if 48<x['length_s']<=52],'>52 s':[x for x in an if x['length_s']>52]}
lbs={k:dict(n=len(v),median_views=st.median([x['life_views'] for x in v]) if v else None) for k,v in lb.items()}
# slot (by actual Rome publish hour)
def slotof(x):
    h=x['hour']; return '18:00' if h==18 else '23:00' if h==23 else f'off-slot ({x["published_rome"][11:]})'
for x in pub: x['actual_slot']=slotof(x)
slots={}
for s in sorted(set(x['actual_slot'] for x in an)):
    g=[x['life_views'] for x in an if x['actual_slot']==s]; slots[s]=dict(n=len(g),median=st.median(g),mean=round(st.mean(g),1),total=sum(g))
# daily timeline channel
lifetime=dict(sum_video_views=sum(x['life_views'] for x in vids),channel_view_count=ch['channel']['view_count'],subscribers=ch['channel']['subscriber_count'],
  likes=sum(x['life_likes'] for x in vids),comments=sum(x['life_comments'] for x in vids),shares_analytics=sum(x['an_shares'] for x in vids),
  minutes_analytics=sum(r['estimated_minutes_watched'] for r in ch['daily']),public_videos=len(pub))
lifetime['likes_per_100']=round(100*lifetime['likes']/lifetime['sum_video_views'],1)
prev=json.load(open(R+'reviews/2026-12-18/analysis.json'))['lifetime']
lifetime['views_since_prev_review']=lifetime['channel_view_count']-prev['channel_view_count']
lifetime['likes_since_prev_review']=lifetime['likes']-prev['likes']
# first-day counts logged by daily runs (analytics.md, Data API)
firstday=[dict(slug='tardigrade',hours=13.5,views=524,src='analytics.md 2026-12-13 18:00 run'),
 dict(slug='peregrine-falcon',hours=13.5,views=289,src='analytics.md 2026-12-12 18:00 run'),
 dict(slug='archerfish',hours=18.5,views=199,src='analytics.md 2026-12-13 18:00 run'),
 dict(slug='cuttlefish-skin',hours=14.3,views=346,src='analytics.md 2026-12-20 23:00 run (public 05:04 Rome per Data API)'),
 dict(slug='chameleon-tongue',hours=20,views=10,src='analytics.md 2026-12-19 23:00 run'),
 dict(slug='electric-eel',hours=19.5,views=72,src='analytics.md 2026-12-12 18:00 run'),
 dict(slug='mantis-shrimp-punch',hours=18.5,views=116,src='analytics.md 2026-12-09 18:00 run'),
 dict(slug='horned-lizard-blood',hours=18.5,views=66,src='analytics.md 2026-12-10 18:00 run')]
out=dict(pulled_at='2026-12-20 20:40 Europe/Rome',analytics_last_day=max(r['date'] for r in daily),analytics_missing=['2026-12-17','2026-12-18','2026-12-19','2026-12-20'],
  lifetime=lifetime,weeks=weeks,channel_daily=ch['daily'],videos=vids,families=fams,corr=corr,length_buckets=lbs,slots=slots,firstday=firstday,
  speko=ch['speko_credit'])
json.dump(out,open(D+'analysis.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({k:out[k] for k in ['analytics_last_day','lifetime','weeks','families','corr','length_buckets','slots']},indent=1))
for x in ranking: print(x['rank'],x['slug'],x['life_views'],x['life_likes'],x['length_s'],x['actual_slot'],x['weekday'],x['an_pct'],x['family'])
