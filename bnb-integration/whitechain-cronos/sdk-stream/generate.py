import json,sys,pathlib
p=pathlib.Path(sys.argv[1]);n=int(sys.argv[2]);scale=1 if sys.argv[3]=='ordinary' else 1<<80
asset='0x'+'12'*20;agent='0x'+'34'*20;recipients=['0x'+'56'*20,'0x'+'78'*20]
policy={'chain':25,'asset':asset,'agent':agent,'revision':'r1','recipients':recipients,'limit':str(n*10*scale),'single':str(97*scale),'from':0,'until':200,'revoked':False}
p.with_suffix('.policy.json').write_text(json.dumps(policy))
with p.open('w') as f:
 for i in range(n):
  # Nonsequential keys; every fourth request repeats the preceding key. Varied values and recipients.
  k=i-1 if i%4==3 else i
  j=(k*7919)%10000019
  row={'chain':25,'asset':asset,'agent':agent,'revision':'r1','recipient':recipients[j%2],'units':str((j%97+1)*scale),'nonce':'0x'+format(j,'064x')}
  f.write(json.dumps(row,separators=(',',':'))+'\n')
