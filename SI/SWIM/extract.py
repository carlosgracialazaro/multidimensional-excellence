import xml.etree.ElementTree as ET
import pandas as pd, hashlib, subprocess, re, csv
from pathlib import Path
from collections import Counter
import sys
def source(check=True):
 rows=[];audit=[]
 for y,city,url,h in list(csv.reader(open('sources.csv')))[1:]:
    f=Path('raw')/(y+'.'+url.split('.')[-1])
    if f.suffix=='.pdf' and not check:continue
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
    if f.suffix=='.lef':
        root=ET.parse(f);meet=root.find('.//MEET')
        assert meet.get('city')==city and meet.get('course')=='LCM'
        A=root.findall('.//ATHLETE')
        assert len(A)==len(set(a.attrib['athleteid'] for a in A))
        ev={e.attrib['eventid']:e for e in root.findall('.//EVENT') if e.get('round')=='PRE' and e.find('SWIMSTYLE').get('relaycount')=='1'}
        assert len(ev)==34
        loc={};stats=Counter()
        for a in A:
            for t in a.findall('./RESULTS/RESULT'):
                if t.get('eventid') not in ev:continue
                e=ev[t.get('eventid')];ss=e.find('SWIMSTYLE')
                sex=e.get('gender');assert sex==a.get('gender')
                p=int(t.get('place'));status=t.get('status','OK');stats[status]+=1
                if status in ('DNS','DSQ'):assert p<1;continue
                assert p>=1 and status=='OK'
                key=tuple(map(int,[e.get('number'),t.get('heat'),t.get('lane')]))
                assert key not in loc
                loc[key]=p
                rows.append([int(y),sex,a.get('athleteid'),ss.get('stroke'),int(ss.get('distance')),p,t.get('swimtime')])
    else:
        text=subprocess.check_output(['pdftotext','-layout',str(f),'-']).decode()
        pdf={}
        for page in text.split('\f'):
            m=re.search(r"Event\s+(\d+)\s+(?:Men|Women)'s \d+m [^\n]*?Heats\s*$",page,re.M)
            if not m or 'Results Summary' not in page:continue
            for line in page.splitlines():
                z=re.match(r'^\s*=?(\d+)\s+(\d+)\s+(\d+)\s+\S',line)
                if z:
                    p,h,l=map(int,z.groups());key=(int(m[1]),h,l)
                    assert key not in pdf
                    pdf[key]=p
        print(y,stats,len(pdf),len(loc),list(set(loc.items())^set(pdf.items()))[:6])
        assert pdf==loc
        audit.append([y,city,len(A),len(ev),len(pdf),stats['DNS'],stats['DSQ']])
 a=pd.DataFrame(rows,columns='year sex id stroke distance place time'.split())
 by=['year','sex','stroke','distance']
 assert not a.duplicated(by+['id']).any() and a.groupby(by).ngroups==102
 assert a.groupby(by).time.rank(method='min').eq(a.place).all()
 a['rank']=a.groupby(by).time.rank();a['N']=a.groupby(by).id.transform('size')
 a['w']=1-(a['rank']-1)/a.N
 a['event']=a.stroke+'_'+a.distance.astype(str)
 if check:pd.DataFrame(audit,columns='year city ids lists ranked DNS DSQ'.split()).to_csv('data/audit.csv',index=False)
 return a
if __name__=='__main__':source()
