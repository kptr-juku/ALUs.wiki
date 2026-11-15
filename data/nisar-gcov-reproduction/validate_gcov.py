"""Full-resolution, chunked Frequency-A comparisons; NaNs are never zero-filled.

Own-footprint moments use finite samples, including zero power. Paired metrics
use the intersection of finite samples. Quicklooks are 32x32 spatial means in
linear power, then converted to dB; they are not used for science statistics.
"""
import argparse
import json
import math
from pathlib import Path

import h5py
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

BASE = 'science/LSAR/GCOV/grids/frequencyA'
TERMS = ['HHHH', 'HVHV', 'numberOfLooks', 'rtcGammaToSigmaFactor']


class Moments:
    def __init__(self):
        self.n = 0
        self.mean = self.m2 = 0.0
        self.lo, self.hi = math.inf, -math.inf
        self.zeros = self.negative = 0

    def add(self, x):
        if not x.size:
            return
        n = x.size
        mean = float(x.mean())
        m2 = float(np.sum((x - mean) ** 2))
        delta = mean - self.mean
        total = self.n + n
        self.m2 += m2 + delta * delta * self.n * n / total
        self.mean += delta * n / total
        self.n = total
        self.lo = min(self.lo, float(x.min()))
        self.hi = max(self.hi, float(x.max()))
        self.zeros += int(np.count_nonzero(x == 0))
        self.negative += int(np.count_nonzero(x < 0))

    def result(self):
        return dict(finite_count=self.n, min=self.lo, max=self.hi,
                    mean=self.mean, population_stddev=math.sqrt(self.m2/self.n),
                    zero_count=self.zeros, negative_count=self.negative)


class Pair:
    def __init__(self):
        self.a, self.b = Moments(), Moments()
        self.cross = self.abs_sum = self.sq_sum = self.signed_sum = self.max_abs = 0.0
        self.exact = 0
        self.relative_bins = np.zeros(6, dtype=np.int64)
        self.near_zero = 0

    def add(self, a, b):
        if not a.size:
            return
        n, old = a.size, self.a.n
        ma, mb = float(a.mean()), float(b.mean())
        self.cross += float(np.sum((a-ma)*(b-mb))) + (
            (ma-self.a.mean)*(mb-self.b.mean)*old*n/(old+n))
        self.a.add(a); self.b.add(b)
        d = b-a
        self.signed_sum += float(d.sum())
        d = np.abs(d)
        self.abs_sum += float(d.sum())
        self.sq_sum += float(np.sum(d*d))
        self.max_abs = max(self.max_abs, float(d.max()))
        self.exact += int(np.count_nonzero(d == 0))
        good = np.abs(a) >= 1e-8
        self.near_zero += int(np.count_nonzero(~good))
        rel = d[good]/np.abs(a[good])
        self.relative_bins += np.histogram(rel, [0,1e-5,1e-4,1e-3,1e-2,1e-1,np.inf])[0]

    def result(self):
        n = self.a.n
        return dict(common_finite_count=n,
                    correlation=self.cross/math.sqrt(self.a.m2*self.b.m2),
                    mae=self.abs_sum/n, rmse=math.sqrt(self.sq_sum/n),
                    max_absolute_difference=self.max_abs, mean_local_minus_official=self.signed_sum/n,
                    exact_equal_count=self.exact,
                    relative_error=dict(denominator='abs(official), restricted to >= 1e-8',
                        excluded_near_zero_count=self.near_zero,
                        bin_edges=[0,1e-5,1e-4,1e-3,1e-2,1e-1,'infinity'],
                        counts=self.relative_bins.tolist()))


def block_mean(a, good, factor=32):
    h,w = a.shape
    shape = (math.ceil(h/factor)*factor, math.ceil(w/factor)*factor)
    values = np.zeros(shape, dtype=np.float64)
    counts = np.zeros(shape, dtype=np.int32)
    # Zeros here are only neutral accumulators for display means. Scientific
    # moments and pair metrics above exclusively receive finite samples.
    values[:h,:w][good] = a[good]
    counts[:h,:w] = good
    view = (shape[0]//factor, factor, shape[1]//factor, factor)
    sums = values.reshape(view).sum(axis=(1,3))
    counts = counts.reshape(view).sum(axis=(1,3))
    out = np.full(sums.shape,np.nan)
    np.divide(sums,counts,out=out,where=counts>0)
    return out


def inventory(group):
    return {k:dict(shape=list(v.shape),dtype=str(v.dtype),chunks=v.chunks,
                   compression=v.compression) for k,v in group.items() if isinstance(v,h5py.Dataset)}


def grid(group):
    x,y = group['xCoordinates'][:],group['yCoordinates'][:]
    dx,dy = float(group['xCoordinateSpacing'][()]),float(group['yCoordinateSpacing'][()])
    assert np.allclose(np.diff(x),dx,rtol=0,atol=1e-9)
    assert np.allclose(np.diff(y),dy,rtol=0,atol=1e-9)
    return dict(epsg=int(group['projection'][()]), shape=[len(y),len(x)],
                geotransform=[float(x[0]-dx/2),dx,0,float(y[0]-dy/2),0,dy])


def plots(samples, run, extent):
    for term, data in samples.items():
        official,local,diff,coverage = data
        db=[]
        for a in [official,local]:
            out=np.full_like(a,np.nan)
            np.log10(a,out=out,where=np.isfinite(a)&(a>0))
            db.append(10*out)
        fig,axes=plt.subplots(1,2,figsize=(13,7),layout='constrained')
        for ax,image,title in zip(axes,db,['Official','Local CPU']):
            im=ax.imshow(image,vmin=-25,vmax=5,cmap='gray',extent=extent)
            ax.set(title=f'{title} Frequency A {term}',xlabel='Easting (km)',ylabel='Northing (km)')
        fig.colorbar(im,ax=axes,label='Gamma-0 (dB; 10 log10 of block-mean linear power)',shrink=.8)
        fig.savefig(run/f'quicklooks/{term.lower()}-official-local.png',dpi=150);plt.close(fig)
        if term=='HHHH':
            fig,ax=plt.subplots(figsize=(8,8),layout='constrained')
            im=ax.imshow(db[1],vmin=-25,vmax=5,cmap='gray',extent=extent)
            ax.set(title='Reproduced NISAR GCOV · 12 September 2026 · A/HHHH',xlabel='Easting (km)',ylabel='Northing (km)')
            fig.colorbar(im,ax=ax,label='Gamma-0 (dB)',shrink=.8)
            fig.savefig(run/'quicklooks/hhhh-local.png',dpi=150);plt.close(fig)
            fig,axes=plt.subplots(1,2,figsize=(13,7),layout='constrained')
            im=axes[0].imshow(np.ma.masked_less_equal(diff,0),norm=LogNorm(1e-7,1e-1),cmap='magma',extent=extent)
            axes[0].set_title('Mean absolute difference · common finite pixels')
            fig.colorbar(im,ax=axes[0],label='Absolute gamma-0 difference (linear power)',shrink=.8)
            im=axes[1].imshow(coverage,vmin=-1,vmax=1,cmap='coolwarm',extent=extent)
            axes[1].set_title('Finite-coverage imbalance per display block')
            fig.colorbar(im,ax=axes[1],label='Local-only fraction − official-only fraction',shrink=.8)
            for ax in axes:ax.set(xlabel='Easting (km)',ylabel='Northing (km)')
            fig.savefig(run/'quicklooks/hhhh-difference.png',dpi=150);plt.close(fig)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('official',type=Path)
    parser.add_argument('local',type=Path)
    parser.add_argument('--run',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args();run=args.run
    result=dict(populations={'own_statistics':'All finite pixels in each layer independently; zeros retained',
        'pair_statistics':'Pixels finite in both products on an exactly matching grid',
        'mask':'All integer mask samples, including fill code; separate from covariance validity'},
        official=args.official.name,local=args.local.name,layers={},quicklook=dict(
            reduction='32x32 finite-sample means, including partial edge blocks',
            db='10*log10 of mean linear power; nonpositive means masked only for display',
            db_limits=[-25,5]))
    samples={}
    with h5py.File(args.official) as of,h5py.File(args.local) as lf:
        a,b=of[BASE],lf[BASE]
        result['inventory']={'official':inventory(a),'local':inventory(b)}
        result['grid']={'official':grid(a),'local':grid(b)}
        assert result['grid']['official']==result['grid']['local']
        for coord in ['xCoordinates','yCoordinates']:
            assert np.array_equal(a[coord][:],b[coord][:])
        result['grid']['exact_coordinate_match']=True
        result['grid']['local_frequency_groups']=[k for k in lf['science/LSAR/GCOV/grids'] if k.startswith('frequency')]
        assert result['grid']['local_frequency_groups']==['frequencyA']
        for term in TERMS:
            if term not in b:
                continue
            assert a[term].shape==b[term].shape
            oa,lb,pair=Moments(),Moments(),Pair()
            official_only=local_only=official_nan=local_nan=official_inf=local_inf=0
            previews=[[],[],[],[]]
            for row in range(0,a[term].shape[0],256):
                x=a[term][row:row+256,:].astype(np.float64)
                y=b[term][row:row+256,:].astype(np.float64)
                xf,yf=np.isfinite(x),np.isfinite(y)
                common=xf&yf
                oa.add(x[xf]);lb.add(y[yf]);pair.add(x[common],y[common])
                official_only+=int(np.count_nonzero(xf&np.isnan(y)))
                local_only+=int(np.count_nonzero(yf&np.isnan(x)))
                official_nan+=int(np.count_nonzero(np.isnan(x)));local_nan+=int(np.count_nonzero(np.isnan(y)))
                official_inf+=int(np.count_nonzero(np.isinf(x)));local_inf+=int(np.count_nonzero(np.isinf(y)))
                if term in ['HHHH','HVHV']:
                    previews[0].append(block_mean(x,xf));previews[1].append(block_mean(y,yf))
                    previews[2].append(block_mean(np.abs(y-x),common))
                    previews[3].append(block_mean(yf.astype(float)-xf.astype(float),np.ones(x.shape,dtype=bool)))
                if row%4096==0:print(term,row,'/',a[term].shape[0],flush=True)
            result['layers'][term]=dict(official=oa.result(),local=lb.result(),common=pair.result(),
                footprint=dict(official_finite_local_nan=official_only,local_finite_official_nan=local_only,
                    official_nan=official_nan,local_nan=local_nan,official_infinite=official_inf,local_infinite=local_inf))
            if term in ['HHHH','HVHV']:samples[term]=[np.concatenate(p) for p in previews]
            (run/'validation/statistics.json').write_text(json.dumps(result,indent=2,allow_nan=False))
        counts=[{},{}];confusion={};unequal=total=0
        for row in (range(0,a['mask'].shape[0],512) if 'mask' in b else []):
            x,y=a['mask'][row:row+512,:],b['mask'][row:row+512,:]
            unequal+=int(np.count_nonzero(x!=y));total+=x.size
            for z,c in zip([x,y],counts):
                vals,ns=np.unique(z,return_counts=True)
                for v,n in zip(vals,ns):c[str(int(v))]=c.get(str(int(v)),0)+int(n)
            vals,ns=np.unique(x.astype(np.uint32)*65536+y,return_counts=True)
            for v,n in zip(vals,ns):
                k=f'{int(v)//65536},{int(v)%65536}'
                confusion[k]=confusion.get(k,0)+int(n)
        result['mask']=dict(official_counts=counts[0],local_counts=counts[1],unequal_count=unequal,
                            total_count=total,confusion_official_local=confusion)
        if 'mask' not in b:
            result['mask']={'comparison':'Not applicable: optional mask output disabled in local benchmark'}
        gt=result['grid']['official']['geotransform'];h,w=a['HHHH'].shape
        extent=[gt[0]/1000,(gt[0]+gt[1]*w)/1000,(gt[3]+gt[5]*h)/1000,gt[3]/1000]
    np.savez_compressed(run/'validation/quicklook-arrays.npz',**{
        f'{t}_{name}':v for t,arr in samples.items() for name,v in zip(['official','local','absdiff','coverage'],arr)})
    plots(samples,run,extent)
    (run/'validation/statistics.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print('Full-resolution validation complete',flush=True)


if __name__=='__main__':
    main()
