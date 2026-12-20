"""Extract and pseudonymise the selected rows of Korf (2023), doi:10.17632/mkzht8948x.2, CC BY 4.0."""
from pathlib import Path
import sys, hashlib, csv, unicodedata
import pandas as pd
p=Path(sys.argv[1])
with p.open('rb') as f:
    h=hashlib.sha256()
    for block in iter(lambda:f.read(2**20),b''): h.update(block)
assert h.hexdigest()=='9c2e62ffc03ab1879cc6ad0bcc29391bd5de8773821b04d32e434074528ebcdb'
events={('road','Individual Road Race'):'RR',('road','Individual Time Trial'):'TT',
        ('cyclo-cross','Individual'):'CX',('mountain-bike','Cross-country Olympic'):'XC',
        ('track','Individual Pursuit'):'IP'}
with p.open(encoding='utf8') as f:
    rows=[r for r in csv.DictReader((l for i,l in enumerate(f) if not i or ';CM - UCI World Championships;' in l),delimiter=';')
          if r['classification']=='CM - UCI World Championships' and r['jr_u23_elite_masters']=='Elite'
          and 2010<=int(r['year'])<=2020 and (r['sport'],r['discipline']) in events]
a=pd.DataFrame(rows)
assert set(a.gender)=={'F','M'} and a['rank'].str.isdecimal().all()
a['event']=[events[k] for k in zip(a.sport,a.discipline)]
a['rank']=a['rank'].astype(int)
assert a['rank'].min()==1 and a.groupby(['year','gender','event']).competition.nunique().max()==1
assert not a[['fullname','country','age']].isin(['','NA']).any().any()
import re
def decode(x):
    return re.sub(r'\\x([a-fA-F0-9]{2})',lambda m:bytes.fromhex(m[1]).decode('cp1252'),x)
assert (a.fullname!=a.fullname.map(decode)).sum()==19
a['fullname']=a.fullname.map(decode)
a['fold']=a.fullname.map(lambda x:''.join(c for c in unicodedata.normalize('NFKD',x.casefold()) if c.isalnum()))
group=['year','gender']
a['id']=a.groupby(group+['fullname','country','age'],sort=False).ngroup()
for key in ['fullname','fold']:
    assert a.groupby(group+[key]).id.nunique().max()==1
assert not a.duplicated(['id','event']).any()
assert not a.duplicated(group+['event','rank']).any()
a[group+['event','id','rank']].to_csv('data/edges.csv',index=False)
print(len(a),a.id.nunique())
