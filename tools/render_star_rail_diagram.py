from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/images/algorithms/boj-18252/rail-clamp.png'
fig, ax = plt.subplots(figsize=(7, 6.5), dpi=180)
ax.set_xlim(-.6, 8.2)
ax.set_ylim(-.8, 9.7)
ax.set_aspect('equal')
ax.axis('off')
ax.plot([1, 5], [0, 9], '--', color='#526d89', lw=1.6, zorder=1)
for x,y,label,offset in [(5,9,'U',(12,0)),(1,0,'D',(12,0))]:
    ax.scatter(x,y,s=140,marker='*',color='#d7962c',zorder=5)
    ax.annotate(label,(x,y),xytext=offset,textcoords='offset points',fontsize=13,color='#263b51')
for i,(y,left,right) in enumerate([(2,4,7),(4,1,6),(6,0,2)],1):
    q=1+4*y/9
    x=min(right,max(left,q))
    ax.plot([left,right],[y,y],color='#99aabd',lw=5,solid_capstyle='round')
    ax.scatter([left,right],[y,y],s=20,color='#70869e')
    if q!=x:
        ax.plot([q,x],[y,y],':',color='#aa7431',lw=1.5)
        ax.scatter(q,y,s=45,facecolor='white',edgecolor='#526d89',zorder=4)
        ax.annotate(f'Q{i}',(q,y),xytext=(-7,12),textcoords='offset points',fontsize=12,color='#526d89')
        ax.annotate('',xy=(x,y+.8),xytext=(q,y+.8),arrowprops=dict(arrowstyle='->',color='#438b7a',lw=1.5))
    ax.scatter(x,y,s=125,marker='*',color='#d7962c',zorder=5)
    ax.annotate(f'P{i}' if q!=x else f'P{i} = Q{i}',(x,y),xytext=(-12,-23),textcoords='offset points',fontsize=12,color='#263b51')
    ax.annotate(f'y{i}',(-.5,y),fontsize=11,color='#70869e')
fig.subplots_adjust(left=.04,right=.96,top=.96,bottom=.04)
fig.savefig(OUT,facecolor='white',bbox_inches='tight',pad_inches=.12)
print(OUT)
