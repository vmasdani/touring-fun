# Mends the inner skin of the windscreen of the Maxi 155 (jalan-desa/assets/models/p_nmax.glb): eight of its faces used a corner of the outer skin,
# whose normal points forward, so they were lit from the wrong side and showed as three small diamonds from the saddle (light in the morning, dark in the afternoon).
# Each such entry of the index list is pointed at the twin corner at the same place with the right normal; nothing else in the file moves.
#   python -P tools/nmax_kaca.py        from the repository root; a second run changes nothing. Run it again after anything writes p_nmax.glb anew.
# Not a maker's mark, so tools/hapus_merek.py has no entry for it: its tables can recolour or move corners, and these corners are shared with the outer skin.
import sys, struct, json; sys.path.insert(0,'tools')
import numpy as np, cat_motor as c
p=c.os.path.join(c.MOD,'p_nmax.glb'); b=bytearray(open(p,'rb').read()); m=c.Motor('nmax'); at=m.p['attributes']; j,A=c.baca(p); pr=j['meshes'][0]['primitives'][0]
N=m.A[at['NORMAL']].astype(float); raw=A[pr['indices']].reshape(-1,3); acc=j['accessors'][pr['indices']]; v=j['bufferViews'][acc['bufferView']]; o=20+struct.unpack_from('<I',b,12)[0]+8+v.get('byteOffset',0)+acc.get('byteOffset',0)
n=0
for i in np.where((m.bahan==8)&m.ada)[0]:
    for k in range(3):
        a=int(m.F[i,k])
        if N[a]@m.n[i]>=0: continue
        assert raw[i,k]==a
        s=[t for t in np.where((m.V==m.V[a]).all(1))[0] if N[t]@m.n[i]>0 and all((m.A[x][t]==m.A[x][a]).all() for q,x in at.items() if q!='NORMAL')]
        t=max(s,key=lambda t:N[t]@m.n[i]); print('face',i,'corner',k,':',a,'->',t,'dot',round(float(N[t]@m.n[i]),2)); struct.pack_into('<I',b,o+4*(3*int(i)+k),int(t)); n+=1
open(p,'wb').write(b); print(n,'entries')
