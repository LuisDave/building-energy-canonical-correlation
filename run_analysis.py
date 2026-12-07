import argparse,json
from pathlib import Path
import pandas as pd
import numpy as np
from src.data import DEFAULT_DATA,ROOT,load_data,design,TARGETS
from src.analysis import fit_cca,describe_model,sensitivity,validate_by_geometry,bootstrap_geometry,geometry_permutation,cross_corr
from src.visualization import make_figures


def run(data=DEFAULT_DATA,out=ROOT/'outputs'):
    out=Path(out); tables=out/'tables'; tables.mkdir(parents=True,exist_ok=True)
    df,groups,audit=load_data(data); x=design(df); y=df[TARGETS]; m=fit_cca(x,y)
    roots,wx,wy,lx,ly,cx,cy,u,v=describe_model(x,y,m)
    scores=pd.DataFrame({'row_id':np.arange(len(df)),'geometry':groups,'U1':u[:,0],'U2':u[:,1],'V1':v[:,0],'V2':v[:,1]})
    folds,pred,metrics=validate_by_geometry(x,y,groups); boot=bootstrap_geometry(x,y,groups); g,perm,null=geometry_permutation(df,groups); sens=sensitivity(df)
    scales=pd.DataFrame({'variable':list(x.columns)+list(y.columns),'mean':np.r_[m.x_mean,m.y_mean],'sample_sd':np.r_[m.x_scale,m.y_scale]})
    example=pd.DataFrame({'variable':list(x.columns)+list(y.columns),'raw':np.r_[x.iloc[0],y.iloc[0]],'standardized':np.r_[(x.iloc[0]-m.x_mean)/m.x_scale,(y.iloc[0]-m.y_mean)/m.y_scale], 'weight_CV1':np.r_[m.a[:,0],m.b[:,0]], 'weight_CV2':np.r_[m.a[:,1],m.b[:,1]]});example['product_CV1']=example.standardized*example.weight_CV1;example['product_CV2']=example.standardized*example.weight_CV2
    matrices={'weights_X':wx,'weights_Y':wy,'loadings_X':lx,'loadings_Y':ly,'cross_loadings_X':cx,'cross_loadings_Y':cy,'correlations':df.corr(),'descriptive_statistics':df.describe().T,'geometry_means':g}
    for name,tab in matrices.items():tab.to_csv(tables/f'{name}.csv')
    for name,tab in {'data_audit':pd.DataFrame([audit]),'canonical_roots':roots,'canonical_scores':scores,'scaler_parameters':scales,'example_row0':example,'geometry_folds':folds,'geometry_predictions':pred,'validation_metrics':metrics,'geometry_bootstrap':boot,'geometry_permutation_summary':perm,'geometry_permutation_null':null,'sensitivity':sens,'geometry_manifest':pd.DataFrame({'row_id':np.arange(len(df)),'geometry':groups}),'bootstrap_quantiles':boot[['rho1','rho2']].quantile([.025,.5,.975]).reset_index(names='quantile'),'geometry_counts':pd.Series(groups).value_counts().sort_index().rename_axis('geometry').reset_index(name='n'),'score_cross_correlations':pd.DataFrame(cross_corr(u,v),columns=['V1','V2']).assign(pair=['U1','U2'])}.items():tab.to_csv(tables/f'{name}.csv',index=False)
    summary={**audit,'main_features':list(x.columns),'rank_X':m.rank_x,'rank_Y':m.rank_y,'canonical_correlations':m.roots.tolist(),'redundancy_X_from_Y':float(roots.redundancy_X_from_Y.sum()),'redundancy_Y_from_X':float(roots.redundancy_Y_from_X.sum()),'geometry_permutation':perm.iloc[0].to_dict(),'bootstrap_replicates':len(boot),'validation_folds':len(folds)}
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    make_figures(df,groups,roots,lx,ly,scores,metrics,boot,null,perm,sens,folds,out/'figures')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Relación entre diseño y demanda energética');p.add_argument('--data',type=Path,default=DEFAULT_DATA);p.add_argument('--out',type=Path,default=ROOT/'outputs');args=p.parse_args();print(json.dumps(run(args.data,args.out),indent=2,ensure_ascii=False))
