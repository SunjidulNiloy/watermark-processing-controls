#!/usr/bin/env python3
"""Prior-work analogue experiments on public CIFAKE cohort.
Not exact reproductions. Labels in parquet: 0=FAKE, 1=REAL; y=1 means AI/fake.
"""
import io, json, math, time, hashlib
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from PIL import Image, ImageFilter, ImageEnhance
import cv2, pywt
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, roc_curve

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(20261213)
MSG=np.array([1,0,1,1,0,1,0,0,1,0,1,1,0,1,0,0],dtype=int)

def load(name):
    t=pq.read_table(DATA/f'cifake-{name}.parquet')
    labels=np.array(t['label'].to_pylist()); y=(labels==0).astype(int) # fake=1
    imgs=[]
    for cell in t['image'].to_pylist():
        imgs.append(np.asarray(Image.open(io.BytesIO(cell['bytes'])).convert('RGB'),dtype=np.uint8))
    return np.stack(imgs),y

def sample_idx(y,n_per,seed):
    r=np.random.default_rng(seed); out=[]
    for c in [0,1]:
        idx=np.where(y==c)[0]; out.append(r.choice(idx,n_per,replace=False))
    out=np.concatenate(out); r.shuffle(out); return out

def feats_color(X):
    # color hist + moments
    out=[]
    for im in X:
        f=[]
        for ch in range(3):
            h,_=np.histogram(im[:,:,ch],bins=16,range=(0,256),density=True); f.extend(h)
            f += [im[:,:,ch].mean()/255, im[:,:,ch].std()/255]
        out.append(f)
    return np.array(out,float)
def feats_fft(X):
    out=[]
    for im in X:
        g=im.mean(axis=2); F=np.abs(np.fft.fftshift(np.fft.fft2(g-g.mean())))
        yy,xx=np.mgrid[-16:16,-16:16]; r=np.sqrt(xx*xx+yy*yy)
        f=[]
        for lo,hi in [(0,2),(2,4),(4,7),(7,11),(11,16),(16,23)]:
            m=(r>=lo)&(r<hi); f.append(np.log1p(F[m].mean()))
        gx=np.diff(g,axis=1); gy=np.diff(g,axis=0)
        f += [np.abs(gx).mean(),np.abs(gy).mean(),g.std(),np.mean(np.abs(g-np.median(g)))]
        out.append(f)
    return np.array(out,float)
def feats_pixel(X):
    return X.reshape(len(X),-1).astype(float)/255.0
FEATURES={'color':feats_color,'fft':feats_fft,'pixel':feats_pixel}

def fit_detector(kind,X,y):
    clf=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,C=1.0,class_weight='balanced'))
    clf.fit(FEATURES[kind](X),y); return clf
def score(clf,kind,X): return clf.predict_proba(FEATURES[kind](X))[:,1]

def metrics(y,s):
    fpr,tpr,_=roc_curve(y,s); ok=fpr<=0.05
    return {'auc':float(roc_auc_score(y,s)),'tpr_at_fpr_le_0.05':float(tpr[ok].max()) if ok.any() else 0.0,
            'recall_at_0.5':float(((s>=0.5)&(y==1)).sum()/max((y==1).sum(),1)),
            'fpr_at_0.5':float(((s>=0.5)&(y==0)).sum()/max((y==0).sum(),1))}
def boot_ci(y,s,n=1000,seed=1):
    r=np.random.default_rng(seed); vals=[]
    idx=np.arange(len(y))
    for _ in range(n):
        b=r.choice(idx,len(idx),replace=True)
        if len(np.unique(y[b]))<2: continue
        vals.append(roc_auc_score(y[b],s[b]))
    return [float(np.percentile(vals,2.5)),float(np.percentile(vals,97.5))]

# DWT-DCT watermark at 256x256, following paper description
def to256(im): return np.asarray(Image.fromarray(im).resize((256,256),Image.BILINEAR))
def embed(im256,msg=MSG,strength=12.0):
    ycc=cv2.cvtColor(im256,cv2.COLOR_RGB2YCrCb).astype(np.float32)
    Y=ycc[:,:,0]
    LL,(LH,HL,HH)=pywt.dwt2(Y,'haar')
    blocks=LL.reshape(16,8,16,8).transpose(0,2,1,3).copy()
    for bi in range(256):
        i,j=divmod(bi,16); b=msg[bi%16]
        dct=cv2.dct(blocks[i,j])
        target=strength*(2*b-1); diff=dct[3,2]-dct[2,3]; adj=(target-diff)/2
        dct[3,2]+=adj; dct[2,3]-=adj
        blocks[i,j]=cv2.idct(dct)
    LL2=blocks.transpose(0,2,1,3).reshape(128,128)
    Y2=pywt.idwt2((LL2,(LH,HL,HH)),'haar')[:256,:256]
    ycc[:,:,0]=np.clip(Y2,0,255)
    return cv2.cvtColor(ycc.astype(np.uint8),cv2.COLOR_YCrCb2RGB)
def decode(im256):
    ycc=cv2.cvtColor(im256,cv2.COLOR_RGB2YCrCb).astype(np.float32)
    LL,_=pywt.dwt2(ycc[:,:,0],'haar')
    blocks=LL.reshape(16,8,16,8).transpose(0,2,1,3)
    diffs=np.zeros((16,16))
    for bi in range(256):
        i,j=divmod(bi,16); dct=cv2.dct(blocks[i,j]); diffs[bi%16,bi//16]=dct[3,2]-dct[2,3]
    med=np.median(diffs,axis=1); bits=(med>=0).astype(int)
    return float(np.mean(bits==MSG)),bits,med

def distort(im,name,seed=0):
    r=np.random.default_rng(seed); pil=Image.fromarray(im)
    if name=='identity': return im.copy()
    if name=='jpeg50':
        b=io.BytesIO(); pil.save(b,format='JPEG',quality=50); return np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB'))
    if name=='jpeg19':
        b=io.BytesIO(); pil.save(b,format='JPEG',quality=19); return np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB'))
    if name=='blur5': return np.asarray(pil.filter(ImageFilter.GaussianBlur(2)))
    if name=='noise16': return np.clip(im.astype(float)+r.normal(0,16,im.shape),0,255).astype(np.uint8)
    if name=='brightness': return np.asarray(ImageEnhance.Brightness(pil).enhance(1.2))
    if name=='contrast': return np.asarray(ImageEnhance.Contrast(pil).enhance(0.8))
    if name=='rotate10': return np.asarray(pil.rotate(10,resample=Image.BILINEAR,fillcolor=(0,0,0)))
    if name=='crop80':
        w,h=pil.size; c=pil.crop((int(w*.1),int(h*.1),int(w*.9),int(h*.9))).resize((w,h),Image.BILINEAR); return np.asarray(c)
    if name=='erase25':
        x=im.copy(); x[96:160,96:160]=127; return x
    if name=='lowres32': return np.asarray(pil.resize((32,32),Image.BILINEAR).resize((256,256),Image.BILINEAR))
    if name=='combo_jpeg_blur': return distort(distort(im,'blur5',seed),'jpeg50',seed)
    raise ValueError(name)

def main():
    t0=time.time(); Xtr,ytr=load('train'); Xte,yte=load('test')
    tr=sample_idx(ytr,8000,1); cal=sample_idx(ytr,2000,2)
    # remove overlap cal from tr deterministically
    tr=np.array([i for i in tr if i not in set(cal.tolist())])
    te=sample_idx(yte,2500,3)
    Xtrain,ytrain=Xtr[tr],ytr[tr]; Xcal,ycal=Xtr[cal],ytr[cal]; Xtest,ytest=Xte[te],yte[te]
    results={'cohort':{'dataset':'CIFAKE public parquet mirror dragonintelligence/CIFAKE-image-dataset','train_n':int(len(tr)),'calibration_n':int(len(cal)),'test_n':int(len(te)),'test_fake':int(ytest.sum()),'test_real':int((1-ytest).sum()),'image_size_native':32,'watermark_size':256,'label':'fake=1, real=0'},'detectors':{}}
    models={}; cal_scores={}; test_scores={}
    for kind in FEATURES:
        models[kind]=fit_detector(kind,Xtrain,ytrain)
        cal_scores[kind]=score(models[kind],kind,Xcal); test_scores[kind]=score(models[kind],kind,Xtest)
        results['detectors'][kind]={**metrics(ytest,test_scores[kind]),'auc_ci95':boot_ci(ytest,test_scores[kind],500,4)}
    # DeepFakeBuster analogue: global AUC weights + confidence
    aucs=np.array([roc_auc_score(ycal,cal_scores[k]) for k in FEATURES]); gw=np.maximum(aucs-.5,0); gw=gw/gw.sum()
    S=np.stack([test_scores[k] for k in FEATURES],axis=1)
    simple=S.mean(1); globalw=S@gw
    conf=np.abs(S-.5)*2; adapt=(S*(gw*conf)).sum(1)/np.maximum((gw*conf).sum(1),1e-9)
    results['deepfakebuster_analogue']={'global_weights':dict(zip(FEATURES,gw.tolist())),'simple_average':metrics(ytest,simple),'global_weighted':metrics(ytest,globalw),'confidence_adaptive':{**metrics(ytest,adapt),'auc_ci95':boot_ci(ytest,adapt,500,5)}}
    np.savez_compressed(OUT/'cifake_scores.npz',ytest=ytest,ycal=ycal,**{f'test_{k}':v for k,v in test_scores.items()},adapt=adapt,simple=simple,globalw=globalw)
    # Guillaro analogue: format-matched vs unmatched training (fft detector)
    def jpeg_batch(X,q=50):
        out=[]
        for im in X:
            b=io.BytesIO(); Image.fromarray(im).save(b,format='JPEG',quality=q); out.append(np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB')))
        return np.stack(out)
    Xtr_j=jpeg_batch(Xtrain); Xte_j=jpeg_batch(Xtest)
    arms={}
    # unmatched: real identity, fake jpeg (format shortcut)
    Xu=Xtrain.copy(); Xu[ytrain==1]=Xtr_j[ytrain==1]
    # matched: both jpeg
    for name,Xa in [('unmatched_format',Xu),('matched_format',Xtr_j),('identity',Xtrain)]:
        m=fit_detector('fft',Xa,ytrain)
        arms[name]={'test_identity':metrics(ytest,score(m,'fft',Xtest)),'test_jpeg50':metrics(ytest,score(m,'fft',Xte_j))}
    results['guillaro_analogue_format_matching']=arms
    # Watermark / WAVES distortions / Wu interference / fusion on subset
    sub=sample_idx(ytest,500,6) # indices within test sample: 500 fake+500 real
    Xs,ys=Xtest[sub],ytest[sub]; base=np.stack([to256(im) for im in Xs])
    marked=np.stack([embed(im) if y==1 else im.copy() for im,y in zip(base,ys)])
    # passive score: downscale back to 32 for fft detector
    def down(X): return np.stack([np.asarray(Image.fromarray(im).resize((32,32),Image.BILINEAR)) for im in X])
    passive_un=score(models['fft'],'fft',down(base)); passive_mk=score(models['fft'],'fft',down(marked))
    agree_un=np.array([decode(im)[0] for im in base]); agree_mk=np.array([decode(im)[0] for im in marked])
    results['wu_interference_analogue']={
      'passive_unmarked':metrics(ys,passive_un),'passive_marked':metrics(ys,passive_mk),
      'mean_score_shift_fake':float(np.mean(passive_mk[ys==1]-passive_un[ys==1])),
      'mean_score_shift_real':float(np.mean(passive_mk[ys==0]-passive_un[ys==0])),
      'watermark_agreement_marked_mean':float(agree_mk.mean()),'watermark_agreement_unmarked_mean':float(agree_un.mean()),
      'marked_recovery_ge13of16':float(np.mean(agree_mk[ys==1]>=13/16)),'real_false_recovery_ge13of16':float(np.mean(agree_un[ys==0]>=13/16))}
    attacks=['identity','jpeg50','jpeg19','blur5','noise16','brightness','contrast','rotate10','crop80','erase25','lowres32','combo_jpeg_blur']
    atk={}
    for a in attacks:
        Xm=np.stack([distort(im,a,100+i) for i,im in enumerate(marked)])
        Xr=np.stack([distort(im,a,100+i) for i,im in enumerate(base)])
        ag_m=np.array([decode(im)[0] for im in Xm]); ag_r=np.array([decode(im)[0] for im in Xr])
        ps=score(models['fft'],'fft',down(Xm))
        # fusion scores
        static=0.5*ps+0.5*ag_m
        gate=np.clip((np.abs(ag_m-.5)-.10)/.40,0,1); gated=(1-gate)*ps+gate*static
        atk[a]={'marked_agreement_mean':float(ag_m[ys==1].mean()),'marked_recovery_ge13of16':float(np.mean(ag_m[ys==1]>=13/16)),
                'real_agreement_mean':float(ag_r[ys==0].mean()),'real_false_recovery_ge13of16':float(np.mean(ag_r[ys==0]>=13/16)),
                'passive':metrics(ys,ps),'static_fusion':metrics(ys,static),'reliability_gate_analogue':metrics(ys,gated)}
    results['waves_distortion_analogue_dwt_dct']=atk
    # ImageDetectBench analogue summary identity + jpeg
    results['imagedetectbench_analogue']={a:{k:atk[a][k] for k in ['passive','static_fusion','reliability_gate_analogue','marked_recovery_ge13of16','real_false_recovery_ge13of16']} for a in ['identity','jpeg50','lowres32']}
    results['runtime_seconds']=time.time()-t0
    (OUT/'cifake_analogue_results.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))
if __name__=='__main__': main()
