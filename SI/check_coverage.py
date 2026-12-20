"""Optional audit of status labels. Reads original files locally. Does not output names."""
import csv,sys,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
events={('road','Individual Road Race'),('road','Individual Time Trial'),('cyclo-cross','Individual'),('mountain-bike','Cross-country Olympic'),('track','Individual Pursuit')}
with open(sys.argv[1],encoding='utf8') as f:
 a=Counter()
 for x in csv.reader((s for s in f if ';CM - UCI World Championships;' in s),delimiter=';'):
  if tuple(x[:2]) in events and x[5]=='Elite' and 2010<=int(x[6])<=2020 and x[2]=='CM - UCI World Championships':
   assert x[8].isdecimal() and int(x[8])>=1
   a[x[16].strip().upper()]+=1
print('Cycling: ranked, LAP, DNF markers',sum(a.values()),a['LAP'],a['DNF'])
assert (sum(a.values()),a['LAP'],a['DNF'])==(6171,236,0)
for full in (True,False):
 total=Counter()
 for y in range(2023,2026):
  root=ET.parse(Path(sys.argv[2])/(str(y)+'.lef'))
  ev=set()
  for e in root.findall('.//EVENT'):
   st=e.find('SWIMSTYLE')
   if e.get('round')=='PRE' and st.get('relaycount')=='1' and (full or (st.get('stroke') in ('FREE','BACK','BREAST','FLY') and st.get('distance') in ('50','100','200'))):ev.add(e.get('eventid'))
  assert len(ev)==(34 if full else 24)
  total.update(t.get('status','OK') for t in root.findall('.//ATHLETE/RESULTS/RESULT') if t.get('eventid') in ev)
 print('Swimming',17 if full else 12,dict(total))
 assert (total['OK'],total['DNS'],total['DSQ'])==((5466,165,47) if full else (4460,138,35))
