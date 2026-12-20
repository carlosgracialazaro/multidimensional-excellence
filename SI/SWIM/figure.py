from analyse import E
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm,LinearSegmentedColormap
import pandas as pd,numpy as np
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
df=pd.read_csv('data/pairs.csv')
z=np.full((12,12),np.nan)
for (u,v),g in df.groupby(['j','k']):
    i=E.index(u);j=E.index(v);z[i,j]=z[j,i]=g.O.sum()
fig,(a,b)=plt.subplots(1,2,figsize=(8,3.8),gridspec_kw={'width_ratios':[1.18,1]})
fig.subplots_adjust(left=.085,right=.97,bottom=.18,top=.81,wspace=.50)
cm=LinearSegmentedColormap.from_list('teal',['#f6f7f7','#ade0dc','#2c8887','#083b4e'])
a.imshow(z,cmap=cm,norm=PowerNorm(.5,vmin=0,vmax=np.nanmax(z)))
for i,j in np.ndindex(z.shape):
 if i!=j:a.text(j,i,str(int(z[i,j])),ha='center',va='center',fontsize=6.9,color='white' if z[i,j]>.35*np.nanmax(z) else '#173341')
for k in [2.5,5.5,8.5]:
 a.axvline(k,color='white',lw=1);a.axhline(k,color='white',lw=1)
a.set_xticks([1,4,7,10],['Free','Back','Breast','Fly'])
a.set_yticks(range(12),[50,100,200]*4,fontsize=8)
a.tick_params(length=0)
for i,l in enumerate(['Free','Back','Breast','Fly']):a.text(-2.8,3*i+1,l,rotation=90,ha='center',va='center',fontsize=8)
a.set_title('(a)  Shared swimmer-editions',loc='left',pad=10,fontsize=10,weight='bold')
for sp in a.spines.values():sp.set_visible(False)
g=df.groupby('type').sum(numeric_only=True).loc[['stroke','distance','neither']]
for i,(c,l,color) in enumerate([('margins','Shared margins','#c16129'),('alignment','Alignment','#166f79')]):
 vals=g[c]/g.O
 ys=np.arange(3)+.16*(2*i-1)
 b.barh(ys,vals,height=.29,color=color,label=l)
 for y,x in zip(ys,vals):b.text(max(0,x)+.003,y,f'{x:.3f}',va='center',fontsize=8)
b.set_yticks(range(3),['Same stroke','Same distance','Neither'])
b.set_xlim(-.015,.13);b.invert_yaxis();b.set_xticks([0,.05,.1])
b.set_xlabel('Excess per shared swimmer-edition')
b.axvline(0,color='#536570',lw=.8);b.spines['left'].set_visible(False)
b.tick_params(axis='y',length=0);b.set_axisbelow(True);b.grid(axis='x',color='.90')
b.set_title('(b)  Joint performance',loc='left',pad=10,fontsize=10,weight='bold')
b.legend(loc='lower center',bbox_to_anchor=(.43,-.43),ncol=2,frameon=False,fontsize=8,handlelength=1)
fig.savefig('swimming.pdf',bbox_inches='tight',pad_inches=.05)
