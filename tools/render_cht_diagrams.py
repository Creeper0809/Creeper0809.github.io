"""Reproduce the CHT article's plots from the two BOJ 13263 examples."""
from pathlib import Path
from fractions import Fraction

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.ticker import MultipleLocator
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/images/algorithms/convex-hull-trick'
OUT.mkdir(parents=True, exist_ok=True)
font_path = Path('C:/Windows/Fonts/malgun.ttf')
if font_path.exists():
    fontManager.addfont(str(font_path))
    plt.rcParams['font.family'] = FontProperties(fname=str(font_path)).get_name()
plt.rcParams.update({
    'font.size': 14, 'axes.labelsize': 15, 'xtick.labelsize': 12,
    'ytick.labelsize': 12, 'mathtext.fontset': 'dejavusans',
    'axes.unicode_minus': False, 'figure.facecolor': 'white',
    'savefig.facecolor': 'white', 'axes.edgecolor': '#8A98A8',
    'text.color': '#24364A', 'axes.labelcolor': '#24364A',
    'xtick.color': '#526173', 'ytick.color': '#526173',
})
BLUE, RED, GREEN, CYAN, PURPLE = '#3976B9', '#D15B58', '#248866', '#419BAD', '#8666B1'
INK, GRID = '#172A3B', '#E7EDF3'
COLORS = [BLUE, RED, GREEN, CYAN, PURPLE]

def dp_values(A, B):
    dp = [0] * len(A)
    for i in range(1, len(A)):
        dp[i] = min(dp[j] + B[j] * A[i] for j in range(i))
    return dp

def intersection(f, g):
    m1,b1=f; m2,b2=g
    return Fraction(b2-b1,m1-m2)

def canvas(xmax, ymax, xtick, ytick):
    fig, ax = plt.subplots(figsize=(10,6.8), dpi=180)
    fig.subplots_adjust(left=.105,right=.975,bottom=.21,top=.86)
    ax.set(xlim=(0,xmax),ylim=(0,ymax),xlabel=r'$x$',ylabel=r'$y$')
    ax.xaxis.set_major_locator(MultipleLocator(xtick))
    ax.yaxis.set_major_locator(MultipleLocator(ytick))
    ax.grid(color=GRID, linewidth=.9)
    ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#AAB5C1')
    ax.xaxis.set_label_coords(1.01,-.045)
    ax.yaxis.set_label_coords(-.065,1.015)
    return fig, ax

def curves(ax, lines, xmax, colors=COLORS):
    x=np.linspace(0,xmax,1001)
    ys=[]
    for (m,b),color in zip(lines,colors):
        y=m*x+b; ys.append(y)
        expr=f'{m}x'+(f'+{b}' if b else '')
        ax.plot(x,y,color=color,lw=2.2,label='$'+expr+'$',zorder=3)
    return x,np.min(ys,axis=0)

def envelope(ax,x,y):
    ax.plot(x,y,lw=7,color='white',zorder=4)
    ax.plot(x,y,lw=3.3,color=INK,zorder=5)

def legend(ax,ncol):
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.035),ncol=ncol,
              frameon=False,handlelength=1.8,columnspacing=1.25,borderaxespad=0)

def ribbon(ax,bounds,xmax):
    # Explicitly shows the interval on which each line attains the minimum.
    trans=ax.get_xaxis_transform()
    for lo,hi,color,label in bounds:
        ax.fill_between([lo,hi],-.205,-.135,transform=trans,clip_on=False,
                        color=color,alpha=.17,lw=0)
        ax.plot([lo,hi],[-.135,-.135],transform=trans,clip_on=False,color=color,lw=3)
        ax.text((lo+hi)/2,-.17,label,transform=trans,ha='center',va='center',color=color,fontsize=13)

def dot(ax,x,y,label,offset,color=INK):
    ax.scatter([x],[y],s=48,c=color,edgecolors='white',linewidths=1.4,zorder=7)
    ax.annotate(label,(x,y),xytext=offset,textcoords='offset points',fontsize=12,
                ha='left' if offset[0]>=0 else 'right',va='center',color=color,
                bbox=dict(facecolor='white',edgecolor='none',pad=2,alpha=.94),zorder=8)

def save(fig,name):
    fig.savefig(OUT/name,dpi=180)
    plt.close(fig)

def sample2():
    A=[1,2,3,10,20,30]; B=[6,5,4,3,2,0]
    dp=dp_values(A,B)
    assert dp==[0,12,18,58,98,138]
    fig,ax=canvas(32,210,5,30)
    # Only states available before the final query, never the future line y=138.
    x,low=curves(ax,list(zip(B[:-1],dp[:-1])),32)
    envelope(ax,x,low); legend(ax,5)
    for xv,yv,offset in [(2,12,(-7,15)),(3,18,(12,10)),(10,58,(12,-12)),(20,98,(12,-12)),(30,138,(-8,16))]:
        ax.vlines(xv,0,yv,color='#A5B2BF',lw=1,linestyle=(0,(4,4)))
        dot(ax,xv,yv,f'({xv}, {yv})',offset)
    ax.vlines(9,0,54,color=GREEN,linestyle=':',lw=1.3)
    ribbon(ax,[(0,9,BLUE,r'$6x$'),(9,32,GREEN,r'$4x+18$')],32)
    save(fig,'01-example-2-envelope.png')

def sample1():
    A=[1,2,3,4,5]; B=[5,4,3,2,0]; dp=dp_values(A,B)
    assert dp==[0,10,15,20,25]
    fig,ax=canvas(5.5,34,1,5)
    x,low=curves(ax,list(zip(B[:-1],dp[:-1])),5.5)
    envelope(ax,x,low); legend(ax,4)
    for xv,yv in zip(A[1:],dp[1:]):
        ax.vlines(xv,0,yv,color='#A5B2BF',lw=1,linestyle=(0,(4,4)))
        dot(ax,xv,yv,f'({xv}, {yv})',(10,-12))
    ribbon(ax,[(0,5.5,BLUE,r'$5x$')],5.5)
    save(fig,'02-example-1-envelope.png')

def removal(stage):
    fig,ax=canvas(16,104,2,20)
    f1,f2,f3=(6,0),(5,12),(4,18)
    assert intersection(f1,f2)==12
    assert intersection(f2,f3)==6
    assert intersection(f1,f3)==9
    lines=[f1,f2] if stage==1 else [f1,f2,f3]
    if stage==3:
        x,low=curves(ax,[f1,f3],16,[BLUE,GREEN])
        ax.plot(x,5*x+12,color=RED,lw=1.5,alpha=.45,linestyle=(0,(5,4)),label=r'$5x+12$  삭제',zorder=2)
    else:
        x,low=curves(ax,lines,16)
    if stage==2:
        ax.fill_between(x,low,5*x+12,color=RED,alpha=.10,zorder=1)
    envelope(ax,x,low); legend(ax,3)
    if stage==1:
        ax.vlines(12,0,72,color=RED,linestyle=':',lw=1.4)
        dot(ax,12,72,'(12, 72)',(-15,18),RED)
        ribbon(ax,[(0,12,BLUE,r'$6x$'),(12,16,RED,r'$5x+12$')],16)
    elif stage==2:
        ax.vlines(6,0,42,color=GREEN,linestyle=':',lw=1.4)
        ax.vlines(12,0,72,color=RED,linestyle=':',lw=1.4)
        dot(ax,6,42,'(6, 42)',(-10,20),GREEN)
        dot(ax,12,72,'(12, 72)',(-15,22),RED)
        dot(ax,9,54,'(9, 54)',(13,-20))
        ribbon(ax,[(0,9,BLUE,r'$6x$'),(9,16,GREEN,r'$4x+18$')],16)
    else:
        ax.vlines(9,0,54,color=GREEN,linestyle=':',lw=1.4)
        dot(ax,9,54,'(9, 54)',(12,-18))
        ribbon(ax,[(0,9,BLUE,r'$6x$'),(9,16,GREEN,r'$4x+18$')],16)
    save(fig,f'0{stage+2}-removal-{stage}.png')

if __name__=='__main__':
    sample2(); sample1()
    for stage in (1,2,3): removal(stage)
    x=np.linspace(-100,100,10001)
    before=np.minimum(6*x,5*x+12)
    after=np.minimum.reduce([6*x,5*x+12,4*x+18])
    assert np.allclose(after,np.minimum(6*x,4*x+18))
    assert np.any(5*x+12 < 6*x)
    print('PASS: example DP values; intersections 12, 6, 9; middle-line removal preserves the envelope')
    print('\n'.join(str(p) for p in sorted(OUT.glob('*.png'))))
