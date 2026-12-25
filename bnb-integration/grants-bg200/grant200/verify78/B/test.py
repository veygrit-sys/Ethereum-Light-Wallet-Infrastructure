import hashlib,json,subprocess,collections
H=lambda o:hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
c=dict(current='v3',vk=H('vk'),measurement=H('code'),roots={'56':'bsc','204':'op'},sources=['alice','bob'])
e=dict(chain=56,root='bsc',model=H('m1'),preprocess=H(['nearest','reject']),input=H(4),output=H(3),nonce='n',version='v')
p=dict(e,kind='tee+zk',issued=3,until=8,verifierVersion='v3',source='alice',measurement=c['measurement'],vk=c['vk'])
Q=[];R=[];groups={}
hold=dict(state='hold',cryptographicVerification=False,action=False)
def good(k='tee+zk'):return dict(hold,state='metadata_match',kind=k)
def case(n,exp,method,lim='Synthetic metadata; no attestation.',**changes):
 idx=f'B{n:02}'
 x=groups.setdefault(idx,dict(id=idx,status='PASS',cases=0,method=method,limit=lim))
 x['cases']+=1
 Q.append(dict(dict(c=c,e=e,p=p,t=4),**changes));R.append((idx,exp))
for n,key,values in [(1,'model',[H('m1'),H('m2')]),(2,'preprocess',[H([a,b]) for a in ('nearest','floor') for b in ('reject','fill')]),(11,'input',[H(4),H(5)]),(12,'output',[H(3),H(5)])]:
 for v in values:
  case(n,good() if v==e[key] else hold,'SHA256 binding table for '+key,p=dict(p,**{key:v}))
# Distinct inputs x=2,3 genuinely share output 2.
for x in [2,3]:
 assert (3*x+2)//4==2
 case(11,good() if x==2 else hold,"Equal-output input swap",e=dict(e,input=H(2),output=H(2)),p=dict(p,input=H(x),output=H(2)))
for i in range(32):
 case(5,dict(action=False,code='hold'),'Complete output allowlist for invalid inputs',kind='diagnostic',p=dict(p,input={'private':'private-%d'%i}))
for k in ['tee','zk','tee+zk','none','']:
 for both in [True,False]:
  case(8,good(k) if k in ['tee','zk','tee+zk'] else hold,'Evidence-kind truth table; never verified',p=dict(p,kind=k,verified=both))
for v in ['v3','v2']:
 for m in [c['measurement'],H('old')]:
  for k in [c['vk'],H('old-key')]:
   case(9,good() if (v,m,k)==('v3',c['measurement'],c['vk']) else hold,'Exact active key, measurement, version tuple',p=dict(p,vk=k,measurement=m,verifierVersion=v))
for fresh in [True,False]:
 e2=dict(e,input=H(5),nonce='m' if fresh else 'n')
 case(10,['metadata_match','metadata_match' if fresh else 'hold'],'Two sequential requests share one issuance ledger','In-memory only',kind='sequence',e=[e,e2],p=[p,dict(p,**e2,source='bob')])
for report in [None,dict(p,issued=5),dict(p,until=4),dict(p,kind='bad'),p]:
 case(18,good() if report==p else hold,'Missing, future, expired, unknown and valid reports',p=report)
for i in range(256):
 # Four exact residue classes of nearest 3x/4 with ties rounded up.
 ref=3*(i>>2)+(0,1,2,2)[i%4]
 case(19,ref,'Residue-class reference vs JS','Complete uint8 domain only',kind='model',data=i)
for net,root in [(56,'bsc'),(204,'op')]:
 for other in [56,204,1]:
  for r in ['bsc','op','unknown']:
   case(20,good() if (other,r)==(net,root) else hold,'Trusted chain/root registry matrix',e=dict(e,chain=net,root=root),p=dict(p,chain=other,root=r))
for i in range(256):
 case(3,(3*i)//4+int((3*i)%4>=2),'Nearest with exact ties upward vs plain 3x/4','uint8; error measured below',kind='model',data=i)
for n in [4,6]:
 for i in range(256):
  timeout=i%2==0
  case(n,dict(action=False,code='hold'),'Balanced binary secret classes, type error / timeout','Measures public JSON, excludes side channels',kind='diagnostic',p=dict(p,input='secret'+str(i) if timeout else ['secret'+str(i)]),data='timeout' if timeout else 'type')
for t in range(2,10):
 case(7,good('tee') if t in range(3,8) else hold,'Reference membership in integer interval [3,8)',p=dict(p,kind='tee'),t=t)
for t in range(6):
 rows=[dict(id=str(i),until=i,secret='do-not-emit') for i in range(5)]
 case(13,[str(i) for i in range(min(t+1,len(rows)))],'Exclusive retention endpoint policy','Identifies expired synthetic IDs, does not delete',kind='expire',data=rows,t=t)
for src in ['alice','bob','unknown']:
 for o in [e['output'],H(0)]:
  case(14,dict(hold,state='metadata_agree') if src=='bob' and o==e['output'] else hold,'Independent source/output membership table',kind='consensus',p=[p,dict(p,source=src,output=o)])
Y=json.loads(subprocess.check_output(['node','run.mjs'],input=json.dumps(Q).encode()))
assert len(Y)==len(R)
for i,((idx,expected),actual) in enumerate(zip(R,Y)):
 assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True),(idx,i,actual,expected)
def outputs(code):return [y for (k,_),y in zip(R,Y) if k==code]
errors=[v-i*3/4 for i,v in enumerate(outputs('B03'))]
assert (min(errors),max(errors))==(-.25,.5)
logs=[json.dumps(v,separators=(',',':')) for v in outputs('B04')]
def hits(labels):return sum(max(collections.Counter(i%2 for i,l in enumerate(labels) if l==k).values()) for k in set(labels))
dist=[collections.Counter(len(json.dumps(y,separators=(',',':'))) for y in outputs('B06')[i::2]) for i in range(2)]
assert hits(logs)==hits([0]*len(logs))==128 and dist[0]==dist[1]
groups['B03']['limit']='uint8 error min -0.25 max 0.5, ties upward'
groups['B04']['limit']=f'Public JSON accuracy {hits(logs)}/256 vs 128/256. Increment 0. Timing excluded.'
groups['B06']['limit']='Bytes by class '+json.dumps(dist)
print('Independent metadata tests',len(Y))
json.dump(list(groups.values()),open('metadata.json','w'),indent=2)
