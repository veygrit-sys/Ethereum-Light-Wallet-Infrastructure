"""Offline wallet integration. Run with policy.json and paper/proofs/vector.json."""
import hashlib
import http.client
import json
from pathlib import Path
import random
import secrets
import statistics
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class Sender:
    """One new instance per independent block. Missing entry means send."""
    def __init__(self, policy, draw=secrets.randbelow):
        self.n, self.table, self.draw = policy['n'], policy['skip'], draw
        self.x = self.y = ''

    def send(self, request):
        if len(self.x) >= self.n:
            raise ValueError('policy horizon exhausted')
        self.x += '1' if request else '0'
        a,b = self.table.get(self.x+'/'+self.y, (0,1))
        send = bool(request or not a or self.draw(b)>=a)
        self.y += '1' if send else '0'
        return send


def main():
    pol = json.loads(Path(sys.argv[1]).read_text())
    raw = Path(sys.argv[2]).read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='3bf8ca13e421fb10e2d5cc9dd51f6a5ab5c19027e43f39b8f717eae1c0b97eb0'
    data = json.loads(raw)
    accounts = data['accounts']
    height = hex(data['height'])
    assert pol['n']==6
    def pack(x):
        return json.dumps(x,separators=(',',':')).encode()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_POST(self):
            body=self.rfile.read(int(self.headers['Content-Length']))
            msg=json.loads(body)
            addr,keys,block=msg['params']
            assert msg['method']=='eth_getProof' and keys==[] and block==height
            a=next(a for a in accounts if a['address']==addr)
            # Only the consumed fields. No new consensus/proof verification.
            reply=pack(dict(jsonrpc='2.0',id=msg['id'],result=dict(address=addr,
                       balance=hex(int(a['heliosWei'])),accountProof=a['proof'])))
            self.send_response(200)
            self.send_header('Content-Length',str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

    server=HTTPServer(('127.0.0.1',0),Handler)
    worker=threading.Thread(target=server.serve_forever,daemon=True)
    worker.start()
    try:
        for rate in (2,4):
            inputs=random.Random(870+rate)
            trace=[inputs.randrange(10)<rate for _ in range(1200)]
            expected=[accounts[i%len(accounts)]['heliosWei'] for i,x in enumerate(trace) if x]
            for mode in ('always','pair','six','raw'):
                rng=random.Random(971)
                calls=req=res=0
                real=[]
                times=[]
                pair={'n':2,'skip':{'00/1':[2,7],'10/1':[1,1]}}
                for i,x in enumerate(trace):
                    if mode in ('pair','six'):
                        model=pol if mode=='six' else pair
                        if i%model['n']==0: sender=Sender(model,rng.randrange)
                        send=sender.send(x)
                    else: send=mode=='always' or x
                    assert send or not x
                    if not send: continue
                    a=accounts[i%len(accounts)]
                    body=pack(dict(jsonrpc='2.0',id=1,method='eth_getProof',
                                   params=[a['address'],[],height]))
                    start=time.perf_counter_ns()
                    conn=http.client.HTTPConnection(*server.server_address,timeout=5)
                    conn.request('POST','/',body,{'Content-Type':'application/json'})
                    response=conn.getresponse()
                    payload=response.read()
                    conn.close()
                    times.append((time.perf_counter_ns()-start)/1000)
                    result=json.loads(payload)['result']
                    assert response.status==200 and result['accountProof']==a['proof']
                    if x: real.append(str(int(result['balance'],16)))
                    calls+=1
                    req+=len(body)
                    res+=len(payload)
                assert real==expected
                print(rate,mode,len(real),calls,req,res,round(statistics.median(times),1),
                      round(sorted(times)[(95*calls-1)//100],1))
    finally:
        server.shutdown()
        worker.join()
        server.server_close()


if __name__=='__main__':
    main()
