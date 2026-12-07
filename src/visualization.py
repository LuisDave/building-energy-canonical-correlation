from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def make_figures(df,groups,roots,lx,ly,scores,metrics,boot,null,perm,sens,folds,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'figure.dpi':130,'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    def save(fig,name):
        fig.tight_layout(); fig.savefig(out/f'{name}.png',dpi=170,bbox_inches='tight'); plt.close(fig)
    fig,ax=plt.subplots(2,3,figsize=(11,6))
    for a,c in zip(ax.flat,['X1','X3','X4','X5','X7','Y1']):a.hist(df[c],bins=15);a.set_title(c);a.set_ylabel('Registros')
    save(fig,'01_distributions')
    fig,ax=plt.subplots(figsize=(7,5)); cols=['X1','X3','X4','X5','X7','Y1','Y2']; mat=df[cols].corr(); im=ax.imshow(mat,vmin=-1,vmax=1,cmap='coolwarm');ax.set_xticks(range(len(cols)),cols);ax.set_yticks(range(len(cols)),cols)
    for i in range(len(cols)):
        for j in range(len(cols)):ax.text(j,i,f'{mat.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8)
    fig.colorbar(im,ax=ax);ax.set_title('Correlaciones de Pearson');save(fig,'02_correlations')
    fig,ax=plt.subplots(figsize=(7,4));points=ax.scatter(df.Y1,df.Y2,c=groups,cmap='viridis',s=15,alpha=.6);fig.colorbar(points,ax=ax,label='Geometría',ticks=range(1,13));ax.set(xlabel='Y1 · calefacción',ylabel='Y2 · refrigeración',title='Demandas energéticas por geometría');save(fig,'03_energy_loads')
    fig,ax=plt.subplots(figsize=(6,4));ax.bar(roots.pair,roots.rho);ax.set_ylim(0,1.08);ax.set_ylabel('Correlación');ax.set_title('Correlaciones canónicas')
    for i,v in enumerate(roots.rho):ax.text(i,v+.02,f'{v:.4f}',ha='center')
    save(fig,'04_canonical_roots')
    fig,ax=plt.subplots(1,2,figsize=(11,4.4))
    for i,a in enumerate(ax,1):
        points=a.scatter(scores[f'U{i}'],scores[f'V{i}'],c=groups,cmap='viridis',s=12,alpha=.6)
        a.set(xlabel=f'U{i} · diseño',ylabel=f'V{i} · demanda',title=f'Par {i}: r={roots.rho.iloc[i-1]:.3f}')
        fig.colorbar(points,ax=a,label='Geometría',ticks=[1,4,7,10,12])
    save(fig,'05_canonical_scores')
    fig,ax=plt.subplots(1,2,figsize=(8,4.5),gridspec_kw={'width_ratios':[1.4,1]})
    for a,tab,title in zip(ax,[lx,ly],['Diseño','Demanda']):
        im=a.imshow(tab,vmin=-1,vmax=1,cmap='coolwarm',aspect='auto');a.set_xticks(range(2),tab.columns);a.set_yticks(range(len(tab)),tab.index);a.set_title(title)
        for i in range(len(tab)):
            for j in range(2):a.text(j,i,f'{tab.iloc[i,j]:.2f}',ha='center',va='center')
    fig.colorbar(im,ax=ax[-1],shrink=.7);save(fig,'06_loadings')
    fig,ax=plt.subplots(figsize=(7,4));w=.32;t=np.arange(2);ax.bar(t-w/2,roots.redundancy_X_from_Y,w,label='X desde Y');ax.bar(t+w/2,roots.redundancy_Y_from_X,w,label='Y desde X');ax.set_xticks(t,roots.pair);ax.set_ylim(0,1);ax.set_ylabel('Proporción media de varianza');ax.legend();save(fig,'07_redundancy')
    fig,ax=plt.subplots(figsize=(8,4));p=metrics.pivot(index='model',columns='target',values='rmse');p.plot.bar(ax=ax,rot=0);ax.set_ylabel('RMSE (escala original)');ax.set_title('Validación dejando fuera una geometría');save(fig,'08_validation')
    fig,ax=plt.subplots(figsize=(8,4));ax.boxplot([boot.rho1,boot.rho2],tick_labels=['CV1','CV2']);ax.set_ylim(0,1.04);ax.set_ylabel('Correlación');ax.set_title('Remuestreo de geometrías');save(fig,'09_bootstrap')
    fig,ax=plt.subplots(figsize=(7,4));ax.hist(null.rho1,bins=30);ax.axvline(perm.rho1.iloc[0],ls='--',label='Observada');ax.set(xlabel='Mayor correlación canónica',ylabel='Permutaciones',title='Referencia por permutación de 12 medias');ax.legend();save(fig,'10_permutation')
    fig,ax=plt.subplots(figsize=(8,4));sens.set_index('variant')[['rho1','rho2']].plot.bar(ax=ax,rot=15);ax.set_ylim(0,1.1);ax.set_ylabel('Correlación');save(fig,'11_sensitivity')
    fig,ax=plt.subplots(figsize=(8,4));ax.plot(folds.geometry,folds.rmse_Y1,'o-',label='Y1');ax.plot(folds.geometry,folds.rmse_Y2,'o-',label='Y2');ax.set(xlabel='Geometría reservada',ylabel='RMSE',title='Error por forma reservada');ax.legend();save(fig,'12_geometry_errors')
