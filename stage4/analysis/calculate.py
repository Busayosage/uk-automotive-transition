"""Rebuilds the analytical exports locally with Python 3.10+ and SQLite. No network calls."""
import hashlib,csv,sqlite3,math
from pathlib import Path
from fractions import Fraction as F
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
DATA.mkdir(exist_ok=True)
def need(x,name):
    if not x: raise ValueError(name)
def rows(name):
    path=ROOT/'inputs'/f'{name}.csv'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    need(digest+'  data/'+path.name in (ROOT/'inputs/parent_hashes.txt').read_text().splitlines(),name)
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,records):
    def val(v):return f'{float(v):.12g}' if isinstance(v,F) else v
    with (DATA/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader()
        for r in records:w.writerow({k:val(v) for k,v in r.items()})
def rounded(x):return math.floor(x+F(1,2))
peers=rows('peers')
fuel=rows('model_fuels')
cases=rows('scenarios')
src={(r['Make'],r['quarter']):r for r in peers}
Q=sorted(set(r['quarter'] for r in peers))
makers=sorted(set(r['Make'] for r in peers))
need(len(src)==len(peers)==180 and len(makers)==6 and Q==[f'{2019+i//4} Q{i%4+1}' for i in range(30)],'calendar')
sea={r['quarter']:r for r in fuel if r['Group']=='SEALION'}
need(len(sea)==30 and len(fuel)==90,'model counts')
for q in Q:
    for col in ('Cars','BEV','PHEV'):
        need(sum(int(r[col]) for r in fuel if r['quarter']==q)==int(src['BYD',q][col]),'model fuel control')
    need(len({src[m,q]['UKCars'] for m in makers})==1,'UK coverage')
def total(m,col,end,n):
    return sum(int(src[m,q][col]) for q in Q[end+1-n:end+1])
def decompose(m,i,n):
    def at(col,end=i):return total(m,col,end,n)
    V,U=at('Cars'),at('UKCars')
    s=F(V,U)
    v=u=d=b=a=h=k=pp=mix=mid=res=None
    if i>=n+3:
        v,u=at('Cars',i-4),at('UKCars',i-4)
        d=V-v
        b=F(v,u)
        pp=100*(s-b)
        a=b*(U-u)
        h=U*(s-b)
        k=v+a
        mix=h/d if d>0 else None
        mid=(s-b)*F(U+u,2)
        res=d-a-h
        need(res==0 and mid+(s+b)*F(U-u,2)==d,'growth bridge')
    return dict(Make=m,Quarter=Q[i],Period='Quarter' if n==1 else 'Rolling year',Start=Q[i-n+1],
                UK=U,Units=V,UKShare=s,PriorUK=u,PriorUnits=v,PriorShare=b,ShareMovePP=pp,NetChange=d,
                MarketEffect=a,AtPriorShare=k,ShareEffect=h,ShareOfGain=mix,MidpointShareEffect=mid,Residual=res)
out=[];base=[]
for m,n in product(makers,[1,4]):
    for i in range(n-1,30):
        r=decompose(m,i,n)
        out.append(r)
        if m!='BYD':continue
        r=r.copy();del r['Make']
        r['BEV']=total(m,'BEV',i,n)
        r['PHEV']=total(m,'PHEV',i,n)
        r['Other']=r['Units']-r['BEV']-r['PHEV']
        for k in ['BEV','PHEV']:
            r['Sealion'+k]=sum(int(sea[q][k]) for q in Q[i+1-n:i+1])
            need(0<=r['Sealion'+k]<=r[k],'fuel subsets')
        need(r['Other']>=0,'negative')
        r['PeriodKey']=Q[i]+' | '+r['Period']
        r['TeslaUnits']=total('TESLA','Cars',i,n)
        base.append(r)
save('impact',base)
save('peer_bridge',out)
# A cross-check that uses a different windowing and prior-period calculation.
with sqlite3.connect(':memory:') as db:
    db.execute('CREATE TABLE src(Make TEXT, quarter TEXT, Cars INTEGER, UKCars INTEGER)')
    db.executemany('INSERT INTO src VALUES(?,?,?,?)',[(r['Make'],r['quarter'],int(r['Cars']),int(r['UKCars'])) for r in peers])
    sql={(m,q,w):v for m,q,w,*v in db.execute((ROOT/'analysis/check.sql').read_text())}
need(len(sql)==len(out)==342,'SQL windows')
for r in out:
    for col,v in zip(('Units','UK','NetChange','MarketEffect','ShareEffect'),sql[r['Make'],r['Quarter'],r['Period']]):
        x=r[col];need((x is None and v is None) or (v is not None and x is not None and abs(x-v)<1e-7),col)
def stress(r,market=0,pp=0,p=0,b=0,l=0):
    """Percent inputs in whole points. Market first, then fuel, then SEALION overlay."""
    V=r['Units']
    need(V>0,'No observed mix')
    U=rounded(r['UK']*(1+F(market,100)))
    share=max(0,min(1,r['UKShare']+F(str(pp))/100))
    factor=U*share/V
    fuel=r['PHEV']*F(p,100)+r['BEV']*F(b,100)
    model=(r['SealionPHEV']*(1+F(p,100))+r['SealionBEV']*(1+F(b,100)))*F(l,100)
    calc=factor*(V+fuel+model)
    # Independent bucket-by-bucket formula including overlapping shocks.
    test=r['Other']+sum((r[key]-r['Sealion'+key]+r['Sealion'+key]*(1+F(l,100)))*(1+F(shock,100)) for key,shock in [('BEV',b),('PHEV',p)])
    need(test*factor==calc and 0<=calc<=U,'overlay')
    prior=r['PriorUnits']
    return dict(PeriodKey=r['PeriodKey'],MarketPct=market,SharePP=pp,PHEVPct=p,BEVPct=b,SealionPct=l,
                ScenarioUK=U,BeforeFuel=U*share,ScenarioExact=calc,ScenarioUnits=rounded(calc),Delta=rounded(calc)-V,
                FinalShare=calc/U,VsPrior=calc/prior-1 if prior else None,
                OffsetBEVRate=F(-p,100)*r['PHEV']/r['BEV'] if r['BEV'] and market==pp==b==l==0 else None)
tests=[];sens=[]
for r in base:
    if not r['Units']:continue
    for p in (0,-10,-20,-30):
        a=stress(r,p=p)
        if p==0:need(a['ScenarioUnits']==r['Units'] and a['FinalShare']==r['UKShare'],'neutral')
        sens.append(a)
    if r['Quarter']=='2026 Q2':
        for args in [(0,0,0,0,0),(0,0,-10,0,0),(0,0,-20,0,0),(0,0,-30,0,0),(0,0,-20,10,-20),(-5,-.75,-10,5,-10),(5,.75,0,0,0),(0,0,0,0,-20)]:
            tests.append(stress(r,*args))
annual=base[-1]
for row in cases:
    result=stress(annual,round(100*float(row['MarketShift'])),float(row['ShareMovePP']))
    need(result['ScenarioUnits']==int(row['BYD']) and result['ScenarioUK']==int(row['UK']),'2027 baseline')
    tests.append(result)
save('sensitivity',sens)
labels=['Actual','PHEV -10','PHEV -20','PHEV -30','Combined','Lower with shocks','Higher','SEALION -20']
for i,a in enumerate(tests):
    a['Case']=labels[i%8] if i<16 else '2027 '+cases[i-16]['Case']
    a['VsFixedTesla']=None if i>=16 else a['ScenarioUnits']-next(r['TeslaUnits'] for r in base if r['PeriodKey']==a['PeriodKey'])
need([a['VsFixedTesla'] for a in tests[:4]]==[452,-340,-1133,-1925],'Tesla control')
save('acceptance',tests)
need([a['ScenarioUnits'] for a in tests[:4]]==[16434,15642,14849,14057],'Q2 outcomes')
need([a['ScenarioUnits'] for a in tests[8:12]]==[69449,66269,63089,59909],'annual outcomes')
print('Independent SQL checks for',len(out),'make/period rows,',sum(r['NetChange']!=None for r in out),'changes')
print('BYD windows',len(base),'sensitivity rows',len(sens),'acceptance cases',len(tests))
