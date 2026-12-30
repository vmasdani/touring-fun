// Counts what really lies in graphics memory, by listening to the WebGL calls: textures with their mipmaps, render targets, geometry buffers. It must run before the game does:
//   python tools/shot.py --port 8101 --place kelok --path "/?jam=10&hemat=ringan" --init tools/cek_memori.js --js @tools/cek_ringan.js --load 150 --out .work/shots/ringan.png
// window.__mem() then returns megabytes: total, tekstur (nTeks of them), rb (samples, depth, shadow map; RB lists them), geo, and S, the sizes that weigh most: "width x height f<format> l<levels> n<how many> <MB>".
// Three bytes per pixel and four count the same (the chip pads them). Not counted: the canvas itself, compiled shaders, the browser's own pictures and the 2D canvases of the map.
(()=>{const P=WebGL2RenderingContext.prototype,M=window.__m={T:new Map(),R:new Map(),B:new Map()},cur=(g,t)=>g.getParameter(t===g.TEXTURE_2D?g.TEXTURE_BINDING_2D:t===g.TEXTURE_2D_ARRAY?g.TEXTURE_BINDING_2D_ARRAY:t===g.TEXTURE_3D?g.TEXTURE_BINDING_3D:g.TEXTURE_BINDING_CUBE_MAP);
const bpp={0x8058:4,0x8C43:4,0x881A:8,0x8814:16,0x822D:2,0x822E:4,0x8229:1,0x8230:8,0x822F:4,0x81A6:4,0x81A5:2,0x8CAC:4,0x88F0:4,0x8CAD:8,0x8051:4,0x8C41:4,0x8C3A:4,0x1908:4,0x1907:4};
const w=(n,f)=>{const o=P[n];P[n]=function(...a){const r=o.apply(this,a);try{f(this,a)}catch(e){}return r}};
const put=(g,t,o)=>{const x=cur(g,t);if(x)M.T.set(x,o)};
w('texStorage2D',(g,[t,l,f,W,H])=>{let s=0;for(let i=0;i<l;i++)s+=Math.max(1,W>>i)*Math.max(1,H>>i);put(g,t,{W,H,D:1,l,f,b:s*(bpp[f]||4)*(t===g.TEXTURE_CUBE_MAP?6:1)})});
w('texStorage3D',(g,[t,l,f,W,H,D])=>{let s=0;for(let i=0;i<l;i++)s+=Math.max(1,W>>i)*Math.max(1,H>>i)*D;put(g,t,{W,H,D,l,f,b:s*(bpp[f]||4)})});
w('texImage2D',(g,a)=>{if(a.length<9||a[1])return;const[t,,f,W,H]=a;const x=cur(g,g.TEXTURE_2D);if(t===g.TEXTURE_2D)put(g,t,{W,H,D:1,l:1,f,b:W*H*(bpp[f]||4)});});
w('texImage3D',(g,a)=>{if(a[1])return;const[t,,f,W,H,D]=a;put(g,t,{W,H,D,l:1,f,b:W*H*D*(bpp[f]||4)})});
w('generateMipmap',(g,[t])=>{const o=M.T.get(cur(g,t));if(o&&o.l===1){o.b*=1.333;o.l=99}});
w('renderbufferStorage',(g,[t,f,W,H])=>M.R.set(g.getParameter(g.RENDERBUFFER_BINDING),{W,H,s:1,f,b:W*H*(bpp[f]||4)}));
w('renderbufferStorageMultisample',(g,[t,s,f,W,H])=>M.R.set(g.getParameter(g.RENDERBUFFER_BINDING),{W,H,s,f,b:W*H*(bpp[f]||4)*Math.max(1,s)}));
w('bufferData',(g,[t,d])=>{const x=g.getParameter(t===g.ELEMENT_ARRAY_BUFFER?g.ELEMENT_ARRAY_BUFFER_BINDING:t===g.UNIFORM_BUFFER?g.UNIFORM_BUFFER_BINDING:g.ARRAY_BUFFER_BINDING);if(x)M.B.set(x,typeof d==='number'?d:d.byteLength)});
w('deleteTexture',(g,[x])=>M.T.delete(x));w('deleteRenderbuffer',(g,[x])=>M.R.delete(x));w('deleteBuffer',(g,[x])=>M.B.delete(x));
window.__mem=()=>{const mb=v=>+(v/1048576).toFixed(1),S={};let t=0,r=0,b=0;for(const o of M.T.values()){t+=o.b;const k=o.W+'x'+o.H+(o.D>1?'x'+o.D:'')+' f'+o.f.toString(16)+' l'+o.l;(S[k]||=[0,0]);S[k][0]++;S[k][1]+=o.b}for(const o of M.R.values())r+=o.b;for(const v of M.B.values())b+=v;
return {tekstur:mb(t),nTeks:M.T.size,rb:mb(r),RB:[...M.R.values()].map(o=>o.W+'x'+o.H+'s'+o.s+'='+mb(o.b)),geo:mb(b),nBuf:M.B.size,total:mb(t+r+b),S:Object.entries(S).sort((a,b)=>b[1][1]-a[1][1]).slice(0,22).map(([k,v])=>k+' n'+v[0]+' '+mb(v[1]))}}})();
