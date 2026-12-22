"""Rebuild the historical panel. Run from hazard with python prepare.py."""
import csv, json, re, datetime, time, urllib.request, pathlib, sys
from shapely.geometry import shape,Point
from collections import defaultdict
P=pathlib.Path
cache=P(sys.argv[1] if len(sys.argv)>1 else '.cache')
cache.mkdir(exist_ok=True)
def get(name,url):
    p=cache/name
    if not p.exists():
        with urllib.request.urlopen(url,timeout=120) as r:
            p.write_bytes(r.read())
    return p
base='https://raw.githubusercontent.com/'
ifi=get('ifi',base+'hydrosenselab/India-Flood-Inventory/db1d8f8321e8dfaebc87369f77474a6e8d66f5fa/v3.0/India_Flood_Inventory_v3.csv')
gl=get('gl',base+'abhaychaudhary18/Global-Landslide-Data-Analysis-using-Python/ef5b50db30f0281df2cf70bd2270e21b9d5759ab/Global_Landslide_Catalog_Export.csv')
if not (cache/'klines').exists():
    import py7zr
    archive=get('districts.7z','https://github.com/ramSeraph/indian_admin_boundaries/releases/download/districts/LGD_Districts.geojsonl.7z')
    with py7zr.SevenZipFile(archive) as z:
        z.extract(path=cache,targets=['LGD_Districts.geojsonl'])
    (cache/'klines').write_text(''.join(l for l in (cache/'LGD_Districts.geojsonl').open() if '"KARNATAKA"' in l))
geo={str(f['properties']['dist_lgd']):shape(f['geometry']) for f in map(json.loads,(cache/'klines').open())}
html=P('../docs/index.html').read_text()
def array(k):return json.loads(re.search('const '+k+'=(.*);',html)[1])
locations={}
for (name,_),(town,lat,lon) in zip(array('geography'),array('points'),strict=True):
    code,=[k for k,g in geo.items() if g.covers(Point(lon,lat))]
    locations[code]=(name,lat,lon)
assert len(locations)==31
records=defaultdict(set)
long_reports=[]
def add(k,d,h,ref):
    if k in locations and 2007<=d.year<=2023:
        records[k,d.isoformat(),h].add(ref)
# Government observations are evidence of presence, with unknown onset.
with open('observations.csv') as observations:
    for obs in csv.DictReader(observations):
        code=obs['lgd']
        assert locations[code][0]==obs['district']
        assert obs['hazard'] in ('flood','landslide')
        add(code,datetime.date.fromisoformat(obs['observed_date']),obs['hazard'],obs['reference'])
for row in csv.DictReader(ifi.open(encoding='utf-8-sig')):
    if not row['Start Date'] or '29' not in row['State_Codes'].split(','):continue
    codes=[k.strip() for k in row['District_LGD_Codes'].split(',')]
    d=datetime.datetime.strptime(row['Start Date'][:10],'%d-%m-%Y').date()
    if not 2007<=d.year<=2023:continue
    cause=row['Main Cause'].lower()
    # Manually reviewed IMD damage descriptions with a single named district.
    if row['UEI'] in {'UEI-IMD-FL-'+x for x in
                       ['2010-0055','2016-0067','2017-0052','2017-0062']}:
        assert len(codes)==1 and re.search('inundated|submerged',row['Extent of damage '],re.I)
        cause='flood (damage description)'
    if 'flood' not in cause and not re.search('land *slide',cause):continue
    duration=int(row['Duration(Days)'])
    end=datetime.datetime.strptime(row['End Date'][:10],'%d-%m-%Y').date()
    if (end-d).days+1!=duration:
        def variants(day):
            return {day,day.replace(month=day.day,day=day.month)} if day.day<=12 else {day}
        choices={(a,b) for a in variants(d) for b in variants(end) if (b-a).days+1==duration}
        if len(choices)!=1:continue
        d,end=choices.pop()

    # Resolve common inventory spelling errors only in Karnataka-only reports.
    if row['State'].strip().lower()=='karnataka':
        aliases={'bagalkotee':'524','beedar':'529','uttar kashia kannada':'550','bijapur':'530','vijayanagara':'738','vijayanagar':'738'}
        for token in row['Districts'].lower().split(','):
            if token.strip() in aliases:codes.append(aliases[token.strip()])
    single=',' not in row['Districts'] and ',' not in row['District_LGD_Codes']
    for k in set(codes):
        if duration>7:
            if k in locations:long_reports.append([locations[k][0],str(d),str(end),row['UEI'],cause.strip()])
            continue
        if 'flood' in cause:add(k,d,'flood',row['UEI'])
        if single and re.search('land *slide',cause):add(k,d,'landslide',row['UEI'])
# District Disaster Management Plan 2022–23, History field (23).
# Merge multiple slides and reactivations on one district day.
for day,tables in [('2021-06-18',[31,32,33,35]), ('2021-07-18',[30,34,36,37,38,39]),
                   ('2021-07-24',[40,41])]:
    for table in tables:
        add('532',datetime.date.fromisoformat(day),'landslide',f'CKM-DDMP-2022-23-T2.{table}')
for row in csv.DictReader(gl.open(encoding='utf-8-sig')):
    if row['country_name']!='India' or row['landslide_category'] not in ['landslide','mudslide']:continue
    point=Point(float(row['longitude']),float(row['latitude']))
    d=datetime.datetime.strptime(row['event_date'][:10].replace('-','/'),'%m/%d/%Y').date()
    for k,g in geo.items():
        if g.contains(point):add(k,d,'landslide','GLC-'+row['event_id'])
(cache/'era').mkdir(exist_ok=True)
with P('panel.tmp').open('w',newline='') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['date','district','lgd','precipitation_mm','flood_refs','landslide_refs'])
    for i,(k,(name,x,y)) in enumerate(locations.items()):
        url=f'https://archive-api.open-meteo.com/v1/archive?latitude={x}&longitude={y}&daily=precipitation_sum&start_date=2007-01-01&end_date=2023-12-31&timezone=Asia%2FKolkata&models=era5'
        if not (cache/f'era/{i}').exists():time.sleep(6)
        data=json.loads(get(f'era/{i}',url).read_text())
        assert abs(data['latitude']-x)<.4 and abs(data['longitude']-y)<.4
        a=data['daily']
        assert len(a['time'])==6209
        for d,mm in zip(a['time'],a['precipitation_sum'],strict=True):
            assert mm is not None and mm>=0
            w.writerow([d,name,k,mm,*['|'.join(sorted(records.get((k,d,h),[]))) for h in ('flood','landslide')]])
P('panel.tmp').replace('hazards.csv')

with open('long_reports.csv','w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['district','start','end','reference','cause'])
    writer.writerows(sorted(long_reports))
