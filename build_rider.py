"""Original CORK8 glTF model generator. Requires numpy, scipy; no external assets."""
import json, struct, math, pathlib
import numpy as np
from scipy.spatial.transform import Rotation
OUT=pathlib.Path(__file__).parent
names=['Root','Hips','Spine','Head','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R','Thigh.L','Shin.L','Foot.L','Thigh.R','Shin.R','Foot.R']
parents=[-1,0,1,2,2,4,5,2,7,8,1,10,11,1,13,14]
P=np.array([[0,0,0],[0,.91,0],[0,1.12,0],[0,1.55,0],[-.235,1.39,0],[-.35,1.12,.025],[-.37,.91,-.045],[.235,1.39,0],[.35,1.12,.025],[.37,.91,-.045],[-.125,.91,0],[-.145,.53,-.075],[-.155,.13,.025],[.125,.91,0],[.145,.53,-.075],[.155,.13,.025]],dtype=float)
# glTF model faces negative Z, camera sees back from positive Z.
colors=[('Jacket',(.034,.12,.105)),('Bibs',(.54,.035,.075)),('Trousers',(.33,.045,.085)),('Helmet',(.035,.05,.06)),('Goggles',(.20,.48,.64)),('Gloves',(.12,.13,.15)),('Boots',(.08,.10,.13)),('Skis',(.86,.12,.20)),('Trim',(.91,.92,.89)),('Face',(.57,.39,.27))]
parts=[]
def form(mat, a, b, rings, joint, other=None, sides=24):
 a,b=np.array(a),np.array(b); v=b-a; v=v/np.linalg.norm(v); u=np.cross(v,[0,0,1]); u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-5 else np.array([1.,0,0]); w=np.cross(v,u); pos=[]; js=[]; ws=[]
 for t,rx,rz in rings:
  for i in range(sides):
   th=2*math.pi*i/sides; pos.append(a+(b-a)*t+rx*math.cos(th)*u+rz*math.sin(th)*w); blend=max(0,min(1,((a+(b-a)*t)[1]-1.04)/.28)) if joint==1 and other==2 else max(0,min(1,(t-.55)/.45))*.85 if other is not None else 0; js.append([joint,other if other is not None else joint,0,0]); ws.append([1-blend,blend,0,0])
 idx=[]
 for r in range(len(rings)-1):
  for i in range(sides):
   x=r*sides+i;y=r*sides+(i+1)%sides; idx += [x,y,x+sides,y,y+sides,x+sides]
 for i in range(1,sides-1): idx += [0,i+1,i,(len(rings)-1)*sides,(len(rings)-1)*sides+i,(len(rings)-1)*sides+i+1]
 parts.append((mat,np.array(pos,np.float32),np.array(idx,np.uint16),np.array(js,np.uint16),np.array(ws,np.float32)))
def blob(mat,center,rad,j):
 x,y,z=center;rx,ry,rz=rad;form(mat,[x,y-ry,z],[x,y+ry,z],[(i/12,max(.001,math.sin(math.pi*i/12))*rx,max(.001,math.sin(math.pi*i/12))*rz) for i in range(13)],j,sides=24)
# padded jacket and bib, baggy pants, connected sleeves
form(0,[0,.78,0],[0,1.52,0],[(0,.16,.12),(.08,.23,.15),(.33,.225,.16),(.60,.245,.17),(.80,.255,.145),(.92,.19,.12),(1,.10,.085)],1,2,24)
form(1,[0,.97,0],[0,1.46,0],[(0,.247,.179),(.08,.251,.186),(.45,.267,.191),(.76,.274,.187),(1,.239,.159)],1,2,sides=32)
# neck/head helmet visor
blob(9,[0,1.56,0],[.09,.12,.085],3);blob(9,[0,1.66,-.005],[.104,.125,.11],3);blob(3,[0,1.72,.016],[.132,.135,.137],3);blob(4,[0,1.68,-.103],[.126,.056,.046],3);blob(3,[0,1.67,.008],[.136,.032,.13],3)
for side,up,fore,hand,thigh,shin,foot in [(-1,4,5,6,10,11,12),(1,7,8,9,13,14,15)]:
 form(0,P[up],P[fore],[(0,.116,.10),(.18,.13,.115),(.48,.108,.103),(.85,.09,.085),(1,.085,.081)],up,fore)
 form(0,P[fore],P[hand],[(0,.093,.083),(.3,.102,.088),(.85,.075,.075),(1,.07,.07)],fore,hand)
 blob(5,P[hand]+[0,-.045,-.02],[.068,.095,.07],hand)
 form(2,P[thigh],P[shin],[(0,.143,.14),(.28,.155,.145),(.63,.14,.133),(1,.118,.115)],thigh,shin)
 form(2,P[shin],P[foot],[(0,.125,.12),(.35,.133,.125),(.78,.117,.11),(1,.123,.114)],shin,foot)
 blob(6,P[foot]+[0,-.055,-.075],[.088,.085,.183],foot)
 for h in [-.025,.025]: blob(8,P[foot]+[0,h,-.14],[.087,.012,.035],foot)
 # ski geometry with curved tips, top sheet color, binding
 x=P[foot,0]; form(7,[x,.025,-.89],[x,.025,.78],[(0,.009,.006),(.035,.055,.012),(.15,.059,.012),(.52,.047,.012),(.9,.055,.012),(.97,.045,.012),(1,.006,.007)],foot,sides=12)
 blob(6,[x,.048,-.035],[.061,.026,.13],foot)
# bib hem and neck collar
form(8,[0,1.0,0],[0,1.025,0],[(0,.253,.192),(1,.253,.192)],1,2,sides=32)
form(0,[0,1.45,0],[0,1.57,0],[(0,.12,.10),(1,.095,.09)],2,sides=24)
# GLB
buf=bytearray(); views=[]; acc=[]
def accessor(a,kind,component,target=None,limits=False):
 a=np.ascontiguousarray(a); off=len(buf); buf.extend(a.tobytes()); buf.extend(b'\0'*((-len(buf))%4)); view={'buffer':0,'byteOffset':off,'byteLength':a.nbytes};
 if target:view['target']=target
 views.append(view); d={'bufferView':len(views)-1,'componentType':component,'count':len(a),'type':kind};
 if limits:d.update(min=np.atleast_1d(np.min(a,axis=0)).tolist(),max=np.atleast_1d(np.max(a,axis=0)).tolist())
 acc.append(d);return len(acc)-1
prims=[]
for m,pos,idx,j,w in parts:
 # geometric normals, correct winding against center of cross-section
 n=np.zeros_like(pos); tri=idx.reshape(-1,3); cross=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]])
 # side faces orientation check via global centroid (convex shape)
 if np.sum(np.einsum('ij,ij->i',cross,pos[tri].mean(axis=1)-pos.mean(axis=0)))<0:tri=tri[:,[0,2,1]];idx=tri.flatten();cross=-cross
 for k in range(3):np.add.at(n,tri[:,k],cross)
 n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
 prims.append({'attributes':{'POSITION':accessor(pos,'VEC3',5126,34962,True),'NORMAL':accessor(n,'VEC3',5126,34962),'JOINTS_0':accessor(j,'VEC4',5123,34962),'WEIGHTS_0':accessor(w,'VEC4',5126,34962)},'indices':accessor(idx,'SCALAR',5123,34963),'material':m})
nodes=[]
for i,name in enumerate(names):
 d={'name':name,'translation':(P[i]-(P[parents[i]] if parents[i]>=0 else 0)).tolist()}; ch=[j for j,p in enumerate(parents) if p==i];
 if ch:d['children']=ch
 nodes.append(d)
nodes.append({'name':'RiderMesh','mesh':0,'skin':0})
ib=[]
for p in P:
 M=np.eye(4,dtype=np.float32);M[:3,3]=-p;ib.append(M.T.flatten())
ibm=accessor(np.array(ib,np.float32),'MAT4',5126)
# Local rotations. Clip names form the asset contract; 3 keys each, no root motion.
def pose(hip=0,spine=0,knee=0,arm=0,grab=None,lean=0):
 d={1:[hip,0,lean],2:[spine,0,-lean*.4],4:[arm,0,-12],7:[arm,0,12],5:[-22,0,0],8:[-22,0,0],10:[-hip*.75,0,-4],13:[-hip*.75,0,4],11:[knee,0,0],14:[knee,0,0],12:[-knee*.45,0,0],15:[-knee*.45,0,0]}
 if grab:
  for j,ang in grab.items():d[j]=ang
 return d
base=pose(12,-18,22,12); crouch=pose(22,-30,39,35); air=pose(9,-15,28,16); clips={'Ride':[base,pose(15,-20,26,10,lean=1.5),base],'Crouch':[base,crouch,crouch],'Air':[air,air,air],'Land':[air,crouch,base], 'Mute':[air,pose(18,-29,51,25,{4:[45,0,35],5:[-65,0,30],7:[-15,0,25]}),air], 'Tail':[air,pose(10,-16,48,20,{7:[-60,0,-15],8:[-25,0,-12],4:[15,0,-30]}),air], 'Japan':[air,pose(18,-31,55,25,{4:[40,0,40],5:[-75,0,-10],13:[-30,15,12]}),air], 'Safety':[air,pose(18,-30,50,20,{7:[38,0,5],8:[-65,0,15]}),air], 'Nose':[air,pose(28,-45,48,20,{4:[50,0,12],5:[-65,0,12],7:[50,0,0],8:[-65,0,0]}),air]}
animations=[]
for name,poses in clips.items():
 times=accessor(np.array([0,.45,.9],np.float32),'SCALAR',5126,limits=True); s=[];c=[]
 for j in sorted(set().union(*[p.keys() for p in poses])):
  q=Rotation.from_euler('xyz',[p.get(j,[0,0,0]) for p in poses],degrees=True).as_quat().astype(np.float32); out=accessor(q,'VEC4',5126);s.append({'input':times,'output':out,'interpolation':'LINEAR'});c.append({'sampler':len(s)-1,'target':{'node':j,'path':'rotation'}})
 animations.append({'name':name,'samplers':s,'channels':c})
g={'asset':{'version':'2.0','generator':'CORK8 Studio original rig'},'scene':0,'scenes':[{'nodes':[0,len(nodes)-1]}],'nodes':nodes,'meshes':[{'name':'Original freestyle rider','primitives':prims}],'skins':[{'name':'Rider skeleton','joints':list(range(len(names))),'skeleton':0,'inverseBindMatrices':ibm}],'materials':[{'name':name,'pbrMetallicRoughness':{'baseColorFactor':[*rgb,1],'metallicFactor':.25 if name=='Goggles' else 0,'roughnessFactor':.3 if name=='Goggles' else .83}} for name,rgb in colors],'animations':animations,'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4); b=bytes(buf); glb=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b;(OUT/'rider.glb').write_bytes(glb)
print(len(parts),'mesh pieces',len(names),'joints',len(animations),'clips',len(glb),'bytes')
