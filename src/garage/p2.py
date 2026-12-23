import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=np.load("segs.npy"); ok=~(np.all(np.abs(S)<1e-6,axis=2).any(axis=1)); S=S[ok]
L=np.linalg.norm(S[:,0]-S[:,1],axis=1); S=S[L>1e-6]; print(len(S), S.reshape(-1,3).min(0), S.reshape(-1,3).max(0))
np.save("clean.npy",S)
for name,(i,j) in {"top":(0,1),"front":(0,2),"side":(1,2)}.items():
    fig,ax=plt.subplots(figsize=(12,12))
    for a,b in S: ax.plot([a[i],b[i]],[a[j],b[j]],'k-',lw=.3)
    ax.set_aspect('equal'); ax.grid(True,lw=.2); fig.savefig(f"c_{name}.png",dpi=80,bbox_inches='tight'); plt.close(fig)
