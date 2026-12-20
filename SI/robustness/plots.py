from stats import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
ink='#172F44'; sea='#007B77'; clay='#B34D22';grey='#637585'; pale='#dae3e8'
mpl.rcParams.update({'font.size':9,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':pale,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'xtick.major.size':0,'ytick.major.size':0,'pdf.fonttype':42,'axes.axisbelow':True})
sports=['Ski','Cycle','Swim'];names=['Alpine skiing','Cycling','Swimming']
def title(ax,t):
 ax.set_title(t,loc='left',pad=10,fontsize=10,weight='bold')
def save(fig,file):
 fig.savefig(file,bbox_inches='tight',pad_inches=.05,metadata={'CreationDate':None})
fig=plt.figure(figsize=(7.1,5.25))
gs=fig.add_gridspec(2,3,height_ratios=[1,1.3],hspace=.62,wspace=.31)
for i,s in enumerate(sports):
 a=fig.add_subplot(gs[0,i]);t=Y.loc[s];z=t.n/t.n.sum()*100
 a.bar(t.index,z,color=sea,width=.72)
 a.set_xticks(t.index);a.set_xlim(0.35,6.65);a.set_ylim(0,105);a.grid(axis='y',color=pale,lw=.6)
 for x,v in z.items():a.text(x,v+2,('%.0f'%v if v>=1 else '<1'),ha='center',fontsize=8)
 a.set_yticks([0,50,100]);a.set_xlabel('Degree')
 if i==0:a.set_ylabel('Athlete-years (%)')
 else:a.set_yticklabels([])
 title(a,('(a)  ' if not i else '       ')+names[i])
a=fig.add_subplot(gs[1,:2]);title(a,'(b)  Score by degree')
for i,s in enumerate(sports):
 t=Y.loc[s];xx=np.arange(len(t))+[0,5,9][i]
 a.vlines(xx,t.S,t.mu,color=grey,lw=1.6)
 a.scatter(xx,t.mu,marker='o',facecolors='white',edgecolors=ink,lw=1.4,label='Conditional mean' if i==0 else None,zorder=3)
 a.scatter(xx,t.S,marker='D',c=clay,s=20,label='Observed' if i==0 else None,zorder=4)
 a.text(xx.mean(),-.19,names[i],transform=a.get_xaxis_transform(),ha='center',fontsize=8)
a.set_xticks([0,1,2,3,5,6,7,9,10,11,12,13,14],list('1234123123456'))
a.set_ylabel('Mean score');a.grid(axis='y',color=pale,lw=.6);a.set_ylim(0,2.1)
a.legend(loc='upper left',fontsize=8,frameon=False,handlelength=1)
a=fig.add_subplot(gs[1,2]);title(a,'(c)  Cycling overlap')
pairs=['RR-CX','RR-XC','RR-IP','CX-XC','CX-IP','XC-IP']
for drop,c,m,dy,l in [('none',sea,'s',-.17,'Five events'),('TT',clay,'^',.17,'Without TT'),('none',ink,'o',0,'Observed')]:
 vals=O.loc[drop].loc[pairs,'observed' if l=='Observed' else 'expectation']
 a.scatter(vals,np.arange(6)+dy,color=c,s=22,label=l,marker=m)
a.set_yticks(range(6),pairs,fontsize=8);a.set_ylim(5.55,-.55);a.set_xlim(-6,133);a.grid(axis='x',color=pale,lw=.6);a.set_xticks([0,40,80,120]);a.set_xlabel('Rider-years')
a.legend(loc='lower right',fontsize=7.6,frameon=False,handlelength=.8,borderpad=0)
save(fig,'comparative.pdf')
fig=plt.figure(figsize=(7.15,6.55))
gs=fig.add_gridspec(6,3,height_ratios=[1,1,1,1,1,3.8],hspace=.29,wspace=.24,top=.89,bottom=.07)
cm=LinearSegmentedColormap.from_list('x',['#f6dfbf','#e3edf0','#74bcb2','#006b69','#122f49'])
fig.text(.065,.982,'(a)  Rank agreement with the reference',weight='bold',fontsize=10)
for j,s in enumerate(sports):
 for i,eta in enumerate(np.arange(5)/4):
  a=fig.add_subplot(gs[i,j]);p=A[(A.sport==s)&(A.eta==eta)].pivot(index='gamma',columns='alpha',values='tau')
  im=a.imshow(p,vmin=.5,vmax=1,cmap=cm,origin='lower',aspect='auto',interpolation='nearest')
  if i==0:a.set_title(names[j],weight='bold',fontsize=9,pad=5)
  a.set_yticks([0,3,6],['.25','2','16'] if j==0 else [],fontsize=7)
  if j==0:a.text(-.27,.5,r'$\eta=$'+f'{eta:g}',transform=a.transAxes,ha='right',va='center',fontsize=8)
  a.set_xticks([0,5,10,15,19],['0','.25','.5','.75','.95'] if i==4 else [],fontsize=8)
  if i==4:a.set_xlabel(r'$\alpha$',labelpad=1)
  if i==0:a.plot(10,2,marker='o',ms=4,mfc='none',mec='white')
  for sp in a.spines.values():sp.set_visible(False)
fig.text(.073,.916,r'$\gamma_*$',fontsize=9)
cb=fig.colorbar(im,cax=fig.add_axes([.675,.966,.225,.015]),orientation='horizontal')
cb.ax.tick_params(labelsize=7,pad=2);cb.ax.set_title(r'$\tau_b$',x=-.11,y=-1.05,fontsize=9,pad=0)
a=fig.add_axes([.09,.025,.365,.216]);title(a,'(b)  Simple measures')
for i,s in enumerate(sports):
 vals=T.loc[s].loc[['Degree','Peak','Sum','Mean'],'tau']
 a.scatter(vals,np.arange(4)+(i-1)*.19,c=[sea,clay,ink][i],marker=['o','s','^'][i],s=22,label=names[i])
a.set_yticks(range(4),['Degree','Peak','Sum','Mean']);a.set_ylim(3.55,-.55);a.set_xlim(0,1.03);a.grid(axis='x',color=pale);a.set_xlabel(r'Median Kendall $\tau_b$')
a.legend(loc='lower left',fontsize=7.5,frameon=False,handlelength=1)
a=fig.add_axes([.635,.025,.275,.216]);title(a,'(c)  Comparable pairs')
for i,s in enumerate(sports):
 x=P.loc[s].fraction.to_numpy()*100
 a.plot(x,[i,i],color=grey,lw=1.3)
 for j,v in enumerate(x):
  a.scatter(v,i,c=[ink,clay][j],marker=['o','D'][j],s=23,zorder=4,label=['All',r'$d\geq 2$'][j] if i==0 else None)
  a.text(v,i+(-.17 if j==0 else .19),f'{v:.1f}',fontsize=7.5,ha='center',va='center')
a.set_yticks(range(3),names,fontsize=8);a.set_ylim(2.95,-.47);a.set_xlim(58,91);a.set_xticks([60,70,80,90]);a.set_xlabel('Pairs (%)');a.grid(axis='x',color=pale);a.legend(ncol=2,loc='lower center',fontsize=8,frameon=False,handlelength=1,borderpad=0)
save(fig,'robustness.pdf')
