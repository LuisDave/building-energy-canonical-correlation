import numpy as np
import pandas as pd
from dataclasses import dataclass
from scipy.linalg import svd
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from .data import design, TARGETS

SEED = 42


def cross_corr(a,b):
    a,b = np.asarray(a),np.asarray(b)
    a=a-a.mean(0); b=b-b.mean(0)
    den=np.sqrt((a*a).sum(0)[:,None]*(b*b).sum(0)[None,:])
    return np.divide(a.T@b,den,out=np.full((a.shape[1],b.shape[1]),np.nan),where=den>0)


@dataclass
class CanonicalModel:
    x_mean: np.ndarray
    x_scale: np.ndarray
    y_mean: np.ndarray
    y_scale: np.ndarray
    a: np.ndarray
    b: np.ndarray
    roots: np.ndarray
    rank_x: int
    rank_y: int

    def transform(self,x,y=None):
        u=((np.asarray(x)-self.x_mean)/self.x_scale)@self.a
        if y is None:
            return u
        return u,((np.asarray(y)-self.y_mean)/self.y_scale)@self.b


def fit_cca(x,y):
    """CCA por SVD de bases ortonormales: no invierte covarianzas singulares."""
    x,y=np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if x.ndim!=2 or y.ndim!=2 or len(x)!=len(y) or len(x)<3:
        raise ValueError('Bloques bidimensionales con las mismas filas.')
    mx,my=x.mean(0),y.mean(0)
    sx,sy=x.std(0,ddof=1),y.std(0,ddof=1)
    sx=np.where(sx>0,sx,1); sy=np.where(sy>0,sy,1)
    zx,zy=(x-mx)/sx,(y-my)/sy
    qx,dx,vx=svd(zx,full_matrices=False); qy,dy,vy=svd(zy,full_matrices=False)
    rx=int((dx>dx[0]*max(zx.shape)*np.finfo(float).eps).sum())
    ry=int((dy>dy[0]*max(zy.shape)*np.finfo(float).eps).sum())
    if min(rx,ry)==0: raise ValueError('Un bloque no tiene variación.')
    l,rho,rt=svd(qx[:,:rx].T@qy[:,:ry],full_matrices=False)
    # Las puntuaciones tienen varianza muestral uno. El signo conjunto es arbitrario.
    a=(vx[:rx].T/dx[:rx])@l*np.sqrt(len(x)-1)
    b=(vy[:ry].T/dy[:ry])@rt.T*np.sqrt(len(x)-1)
    v=zy@b
    signs=np.where(cross_corr(zy,v)[0]>=0,1.,-1.)
    return CanonicalModel(mx,sx,my,sy,a*signs,b*signs,np.clip(rho,0,1),rx,ry)


def describe_model(x,y,m):
    u,v=m.transform(x,y); lx=cross_corr(x,u); ly=cross_corr(y,v)
    cx=cross_corr(x,v); cy=cross_corr(y,u)
    cols=[f'CV{i+1}' for i in range(len(m.roots))]
    roots=pd.DataFrame({'pair':cols,'rho':m.roots,'rho_squared':m.roots**2,'wilks_lambda_remaining':[np.prod(1-m.roots[i:]**2) for i in range(len(cols))], 'variance_X':(lx**2).mean(0),'variance_Y':(ly**2).mean(0),'redundancy_X_from_Y':(lx**2).mean(0)*m.roots**2,'redundancy_Y_from_X':(ly**2).mean(0)*m.roots**2})
    def table(values,names): return pd.DataFrame(values,index=names,columns=cols).rename_axis('variable')
    return roots,table(m.a,x.columns),table(m.b,y.columns),table(lx,x.columns),table(ly,y.columns),table(cx,x.columns),table(cy,y.columns),u,v


def sensitivity(df):
    rows=[]
    for name in ['main','replace_wall','all_continuous','with_categories']:
        x=design(df,name); m=fit_cca(x,df[TARGETS])
        rows.append({'variant':name,'features':x.shape[1],'rank_X':m.rank_x,'rho1':m.roots[0],'rho2':m.roots[1]})
    return pd.DataFrame(rows)


def validate_by_geometry(x,y,groups):
    """Cada forma se reserva completa. Se ajusta escala, CCA y regresión dentro del pliegue."""
    x,y=np.asarray(x),np.asarray(y); pred=[]; folds=[]
    for tr,te in LeaveOneGroupOut().split(x,y,groups):
        m=fit_cca(x[tr],y[tr]); u,v=m.transform(x[tr],y[tr]); ut,vt=m.transform(x[te],y[te]);
        # Dos scores X; regresión de las cargas originales, no de los scores Y de prueba.
        p=LinearRegression().fit(u,y[tr]).predict(ut)
        one=LinearRegression().fit(u[:,:1],y[tr]).predict(ut[:,:1])
        ols=LinearRegression().fit(x[tr],y[tr]).predict(x[te]); baseline=np.broadcast_to(y[tr].mean(0),p.shape)
        folds.append({'geometry':int(groups[te[0]]),'n_train':len(tr),'n_test':len(te),'train_rho1':m.roots[0],'train_rho2':m.roots[1], 'rmse_Y1':np.sqrt(mean_squared_error(y[te,0],p[:,0])),'rmse_Y2':np.sqrt(mean_squared_error(y[te,1],p[:,1]))})
        for i,idx in enumerate(te):
            row={'row_id':int(idx),'geometry':int(groups[idx]),'Y1':y[idx,0],'Y2':y[idx,1],'U1':ut[i,0],'U2':ut[i,1],'V1':vt[i,0],'V2':vt[i,1]}
            for name,values in [('cca2',p),('cca1',one),('ols',ols),('mean',baseline)]:
                for j,target in enumerate(TARGETS):row[f'{name}_{target}']=values[i,j]
            pred.append(row)
    pred=pd.DataFrame(pred).sort_values('row_id'); metrics=[]
    for name in ['cca2','cca1','ols','mean']:
        for target in TARGETS:
            actual=pred[target]; estimated=pred[f'{name}_{target}']
            metrics.append({'model':name,'target':target,'rmse':np.sqrt(mean_squared_error(actual,estimated)),'mae':mean_absolute_error(actual,estimated),'r2':r2_score(actual,estimated)})
    return pd.DataFrame(folds),pred,pd.DataFrame(metrics)


def bootstrap_geometry(x,y,groups,reps=200):
    rng=np.random.default_rng(SEED); unique=np.unique(groups); rows=[]
    for r in range(reps):
        ix=np.concatenate([np.flatnonzero(groups==g) for g in rng.choice(unique,len(unique),replace=True)])
        m=fit_cca(x.iloc[ix],y.iloc[ix]); rows.append({'replicate':r+1,'distinct_geometry':len(np.unique(groups[ix])),'rank_X':m.rank_x,'rho1':m.roots[0],'rho2':m.roots[1]})
    return pd.DataFrame(rows)


def geometry_permutation(df,groups,reps=1999):
    # Contraste exploratorio entre medias de formas: no permutar filas de un diseño factorial repetido.
    g=df.assign(geometry=groups).groupby('geometry').mean(numeric_only=True)
    x=g[['X1','X3','X4','X5']]; y=g[TARGETS]; observed=fit_cca(x,y).roots
    rng=np.random.default_rng(SEED); rows=[]
    for i in range(reps):
        r=fit_cca(x,y.iloc[rng.permutation(len(y))]).roots
        rows.append({'replicate':i+1,'rho1':r[0],'rho2':r[1],'wilks':np.prod(1-r*r)})
    null=pd.DataFrame(rows); lam=np.prod(1-observed**2)
    result=pd.DataFrame([{'unit':'geometry_mean','n':len(g),'rho1':observed[0],'rho2':observed[1],'wilks':lam,'permutations':reps,'p_global_wilks':(1+(null.wilks<=lam).sum())/(reps+1),'p_max_root':(1+(null.rho1>=observed[0]).sum())/(reps+1)}])
    return g,result,null
