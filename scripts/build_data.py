import csv, json, sys, collections, re
import os
B=os.environ.get('GTFS_DIR','gtfs')+'/'
def rd(p): return csv.DictReader(open(B+p, encoding='utf-8-sig'))
def tmin(t):
    h,m,s=map(int,t.strip().split(':')); return h*60+m+s/60
stops=[]; sidx={}
def addstop(key,name,lat,lon,mode):
    sidx[key]=len(stops); stops.append([name.strip(),round(float(lat),5),round(float(lon),5),mode])
for r in rd('metro/stops.txt'): addstop('m'+r['stop_id'],r['stop_name'],r['stop_lat'],r['stop_lon'],0)
for r in rd('bus/stops.txt'): addstop('b'+r['stop_id'],r['stop_name'],r['stop_lat'],r['stop_lon'],1)
COL={'RED':'#e2231a','BLUE':'#2b6cc4','YELLOW':'#f5c400','GREEN':'#2e9e46','VIOLET':'#8a3fa0','MAGENTA':'#c2187a','PINK':'#f27aa8','AQUA':'#16b3c4','GRAY':'#8c8c8c','ORANGE/AIRPORT':'#f08a24','RAPID':'#4a6fa5'}
routes=[]
def build(pref, routesfile, tripsfile, stfile, meta):
    rinfo={r['route_id']:r for r in rd(routesfile)}
    trip_route={}; route_trips=collections.defaultdict(list); trip_shape={}
    for t in rd(tripsfile):
        if pref=='m' and t['service_id']!='weekday': continue
        trip_route[t['trip_id']]=t['route_id']; route_trips[t['route_id']].append(t['trip_id']); trip_shape[t['trip_id']]=t['shape_id']
    cnt=collections.Counter(); first={}
    for r in rd(stfile):
        tid=r['trip_id']
        if tid not in trip_route: continue
        cnt[tid]+=1
        if r['stop_sequence'] in ('0','1') and tid not in first: first[tid]=tmin(r['departure_time'])
    best={}
    for rid,ts in route_trips.items():
        best[rid]=max(ts,key=lambda t:cnt[t])
    want={v:k for k,v in best.items()}
    seqs=collections.defaultdict(list)
    for r in rd(stfile):
        if r['trip_id'] in want: seqs[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],tmin(r['arrival_time'])))
    out=[]
    for rid,tid in best.items():
        s=sorted(seqs[tid])
        if len(s)<2: continue
        t0=s[0][2]
        st=[sidx[pref+x[1]] for x in s]; tm=[round(x[2]-t0,1) for x in s]
        # headway: departures 7-21h
        deps=sorted(first[t] for t in route_trips[rid] if t in first and 420<=first[t]<=1260)
        hw = round(840/len(deps),1) if deps else 30
        out.append(meta(rinfo[rid],st,tm,hw,trip_shape[tid]))
    return out
def mmeta(r,st,tm,hw,shp):
    ln=r['route_long_name']; line,_,desc=ln.partition('_')
    return {'n':line.title().replace('Orange/Airport','Airport Express').replace('Rapid','Rapid Metro')+' Line','d':desc.replace('  ',' '),'m':0,'c':COL.get(line,'#555'),'h':hw,'s':st,'t':tm,'shp':shp}
def bmeta(r,st,tm,hw,shp):
    n=re.sub(r'(UP|DOWN)$','',r['route_short_name'])
    return {'n':n,'d':r['route_desc'],'m':1,'c':'#1f8a5b' if r['agency_id']=='DTC' else '#2f6fb0','h':min(hw,60),'s':st,'t':tm,'a':r['agency_id']}
mr=build('m','metro/routes.txt','metro/trips.txt','metro/stop_times.txt',mmeta)
# metro shapes
need={r['shp'] for r in mr}; shp=collections.defaultdict(list)
for r in rd('metro/shapes.txt'):
    if r['shape_id'] in need: shp[r['shape_id']].append((int(r['shape_pt_sequence']),round(float(r['shape_pt_lat']),5),round(float(r['shape_pt_lon']),5)))
for r in mr:
    r['g']=[[a,b] for _,a,b in sorted(shp[r.pop('shp')])]
br=build('b','bus/routes.txt','bus/trips.txt','bus/stop_times.txt',bmeta)
print(len(mr),len(br),len(stops),file=sys.stderr)
json.dump({'stops':stops,'routes':mr+br,'src':{'metro':'DMRC static GTFS (Aug 2023)','bus':'DTC + DIMTS static GTFS v32 (Oct 2026)'}},open(sys.argv[1],'w'),separators=(',',':'))
