import numpy as np
from PIL import Image
import glob,json
data=np.array([np.array(Image.open(f)) for f in sorted(glob.glob('images/*.png'))],dtype=float)
L=np.array([457,532,594,633,780])
carrier=2*np.pi*8*np.arange(768)[None,:]/L[:,None]
rail=data[:,:48,:].mean(1)
a=(rail-rail.mean(1)[:,None])@np.exp(-1j*carrier.T)/384
groups=np.argmax(abs(a),axis=1)
print(data.shape)
for i,l in enumerate(L):
 ids=np.flatnonzero(groups==i)
 print(l,ids,np.round(abs(a[ids,i]),2), np.round(np.angle(a[ids,i])*5/(2*np.pi),3))
obs=[]
for i,l in enumerate(L):
 ids=np.flatnonzero(groups==i)
 ids=ids[np.argsort(np.angle(a[ids,i]))]
 phasor=np.einsum('t,tyx->yx',np.exp(-2j*np.pi*np.arange(5)/5)*.4,data[ids])*np.exp(-1j*carrier[i])
 ref=phasor[:48].mean()
 facet=phasor[48:].reshape(12,48,16,48).mean(axis=(1,3))
 obs.append(np.angle(facet/ref).ravel())
 print(l,'order',ids,'min amplitude',np.min(abs(phasor)))
heights=np.arange(0,100001,10)
pred=4*np.pi*heights[None,:]/L[:,None]
cost=10-2*(np.exp(1j*np.array(obs).T)@np.exp(-1j*pred)).real
idx=cost.argmin(axis=1)
sol=heights[idx].reshape(12,16)
print('worst residual rad',np.max(abs(np.angle(np.exp(1j*(np.array(obs)-pred[:,idx]))))))
print('worst best cost',cost.min(1).max(),'best runner up cost',np.partition(cost,1,axis=1)[:,1].min())
print(sol)
with open('answer.json','w') as f:
 f.write('{"height_nm": [\n'+',\n'.join('  '+json.dumps(r) for r in sol.tolist())+'\n]}\n')
