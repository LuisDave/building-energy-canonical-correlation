import numpy as np
import pandas as pd
from sklearn.cross_decomposition import CCA
from src.data import load_data, design, TARGETS
from src.analysis import fit_cca, describe_model, cross_corr, validate_by_geometry, sensitivity, geometry_permutation, bootstrap_geometry


def test_audit():
    d,g,a=load_data(); assert d.shape==(768,10); assert a['missing']==a['duplicates']==0
    assert a['surface_identity_max_error']==0; assert len(set(g))==12; assert np.all(np.bincount(g)[1:]==64)


def test_roots_and_reference():
    d,_,_=load_data(); x=design(d); y=d[TARGETS]; m=fit_cca(x,y)
    model=CCA(n_components=2,max_iter=10000,tol=1e-12).fit(x,y); u,v=model.transform(x,y)
    np.testing.assert_allclose(m.roots,np.diag(cross_corr(u,v)),atol=1e-6)
    np.testing.assert_allclose(m.roots,[.9571033243,.3290890214],atol=1e-8)


def test_orthogonality():
    d,_,_=load_data(); x=design(d); y=d[TARGETS]; m=fit_cca(x,y);u,v=m.transform(x,y)
    np.testing.assert_allclose(np.cov(u.T),np.eye(2),atol=1e-10)
    np.testing.assert_allclose(np.cov(v.T),np.eye(2),atol=1e-10)
    np.testing.assert_allclose(cross_corr(u,v),np.diag(m.roots),atol=1e-10)


def test_redundancy():
    d,_,_=load_data(); x=design(d);y=d[TARGETS];m=fit_cca(x,y)
    roots,_,_,lx,ly,cx,cy,_,_=describe_model(x,y,m)
    np.testing.assert_allclose(cy,ly*m.roots,atol=1e-10)
    np.testing.assert_allclose(cx,lx*m.roots,atol=1e-10)
    np.testing.assert_allclose(roots.redundancy_Y_from_X,(cy**2).mean(0),atol=1e-10)


def test_rank_and_invariance():
    d,_,_=load_data(); s=sensitivity(d)
    assert list(s.rank_X)==[5,5,5,13]
    np.testing.assert_allclose(s.iloc[:3][['rho1','rho2']],np.tile(s.iloc[0][['rho1','rho2']].to_numpy(dtype=float),(3,1)),atol=1e-10)


def test_group_validation():
    d,g,_=load_data(); f,p,m=validate_by_geometry(design(d),d[TARGETS],g)
    assert len(f)==12 and (f.n_test==64).all() and (f.n_train==704).all()
    assert list(p.row_id)==list(range(768)); assert np.array_equal(p.geometry,g)
    np.testing.assert_allclose(p[['cca2_Y1','cca2_Y2']],p[['ols_Y1','ols_Y2']],atol=1e-8)


def test_permutation_reproducible():
    d,g,_=load_data(); _,p,n=geometry_permutation(d,g,19); _,p2,n2=geometry_permutation(d,g,19)
    pd.testing.assert_frame_equal(n,n2); assert p.n.iloc[0]==12; assert 0<p.p_global_wilks.iloc[0]<=1


def test_bootstrap_reproducible():
    d,g,_=load_data(); x=design(d);y=d[TARGETS];b=bootstrap_geometry(x,y,g,5)
    pd.testing.assert_frame_equal(b,bootstrap_geometry(x,y,g,5)); assert b.distinct_geometry.between(1,12).all()
