from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
OUT=Path(__file__).resolve().parent/'figuras'
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#263c38','text.color':'#263c38','axes.titleweight':'bold'})
green='#35634d';orange='#b77338';blue='#2d6b89'
fig,axs=plt.subplots(1,2,figsize=(7,2.0),layout='constrained')
ax=axs[0];ax.plot([0,100],[0,20],color=green,lw=3);ax.plot([0,100,100],[0,0,20],color='#8a918c',ls='--');ax.text(35,-5,'100 m horizontales',fontsize=9);ax.text(103,9,'20 m',fontsize=9);ax.set(xlim=(-5,130),ylim=(-8,30),title='Pendiente: 20 %',xlabel='Distancia horizontal (m)',ylabel='Altura relativa (m)');ax.set_xticks([0,100]);ax.set_yticks([0,20])
ax=axs[1];xx=np.arange(5);z=np.array([95,105,130,105,95]);ax.plot(xx,z,'o-',color=green);ax.axhline(100,color=orange,ls='--');ax.annotate('Centro: 130 m',xy=(2,130),xytext=(.4,137),arrowprops={'arrowstyle':'->','color':green},fontsize=9);ax.text(.1,102,'Media de vecinos: 100 m',fontsize=9,color=orange);ax.set(title='TPI: +30 m',ylim=(85,150),xlabel='Posición en un perfil ilustrativo',ylabel='Elevación (m)');ax.set_xticks([])
fig.savefig(OUT/'topografia.png',dpi=220);plt.close(fig)
fig,ax=plt.subplots(figsize=(6.6,1.8),layout='constrained');x=np.arange(4);v=np.array([.4,.6,.7,.8]);ax.plot(x,v,'o-',lw=2,color=green);ax.plot(.3,.46,'o',color=orange,ms=9);ax.annotate('P10 = 0,46\nentre el primero y el segundo',(.3,.46),xytext=(1.2,.42),arrowprops={'arrowstyle':'->','color':orange},fontsize=10);ax.set(ylim=(.32,.89),xlim=(-.2,3.2),ylabel='NDVI ordenado');ax.set_xticks(x,['1.º: 0,40','2.º: 0,60','3.º: 0,70','4.º: 0,80']);ax.grid(axis='y',alpha=.15);fig.savefig(OUT/'p10.png',dpi=220);plt.close(fig)
fig,ax=plt.subplots(figsize=(6.7,1.9),layout='constrained');ax.plot(0,0,'o',color=orange,ms=8);ax.text(-5,-50,'Píxel x',ha='left',fontsize=10)
for start,name,area in [(120,'P1','20 ha'),(240,'P2','100 ha'),(400,'P3','500 ha')]:
 ax.add_patch(Rectangle((start,-25),55,50,facecolor=green,alpha=.85));ax.text(start+27,38,name+'\n'+area,ha='center',fontsize=9);ax.annotate('',(start,-36),(0,-36),arrowprops={'arrowstyle':'->','color':'#909893','lw':.8});ax.text(start,-60,str(start)+' m',ha='center',fontsize=9)
ax.axvline(500,ls='--',color=blue);ax.text(498,76,'Límite de búsqueda: 500 m',ha='right',va='bottom',fontsize=8,color=blue);ax.set(xlim=(-15,515),ylim=(-78,83));ax.axis('off');fig.savefig(OUT/'parches.png',dpi=220);plt.close(fig)
# Comprobaciones de los ejemplos usados en el PDF.
assert np.isclose(np.percentile([.8,.4,.7,.6],10),.46)
assert np.isclose(np.mean([.8,.4,.7,.6]),.625)
assert np.isclose(np.median([.8,.4,.7,.6]),.65)
assert np.isclose(sum(v*w for v,w in zip([.8,.8,.8,.4,.8,.8],[.2,.25,.15,.15,.1,.15])),.74)
b=sum(v*w for v,w in zip([1,.8,np.log(101)/np.log(1001),.4,.8],[.3,.2,.2,.2,.1]));assert np.isclose(b,.7536,atol=1e-4)
print('Figuras y ejemplos numéricos verificados; B=',b)
