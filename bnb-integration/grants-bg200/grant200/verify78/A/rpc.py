"""Independent local MCP evaluator. Synthetic one-receipt and one-cancel model only."""
import asyncio, json, sys
from importlib.metadata import version
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

server=FastMCP('LocalReview',log_level='ERROR')

@server.tool(annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,openWorldHint=False))
def review(events:list[dict],now:int,over:bool)->str:
    seen={e['type']:e for e in sorted(events,key=lambda x:x['at']) if e['at']<=now}
    x,y=seen.get('cancel'),seen.get('receipt')
    if over:reason='budget'
    elif x and y and x['at']==y['at'] and (x['seq'] is None or y['seq'] is None or x['seq']==y['seq']):reason='unordered'
    elif x:reason='canceled'
    elif not y:reason='missing_receipt'
    elif now>=10:reason='deadline'
    else:reason='observed'
    return json.dumps({'state':'review_candidate' if reason=='observed' else 'hold','reason':reason,'action':False})

async def client():
    assert version('mcp')=='1.29.0'
    params=StdioServerParameters(command=sys.executable,args=['-B',__file__,'serve'])
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools=(await session.list_tools()).tools
            assert [t.name for t in tools]==['review'] and tools[0].annotations.readOnlyHint
            rows=[]
            for at,when,seq in [(8,9,1),(9,8,1),(9,9,None),(9,9,1),(9,11,1),(7,12,1)]:
                pair=[dict(type='receipt',at=at,seq=0),dict(type='cancel',at=when,seq=seq)]
                for events in (pair,pair[::-1]):
                    for now in [9,10,11]:
                        for over in [False,True]:
                            args=dict(events=events,now=now,over=over)
                            res=await session.call_tool('review',args)
                            assert not res.isError
                            rows.append([args,json.loads(res.content[0].text)])
            print(json.dumps(rows))
if __name__=='__main__':
    if len(sys.argv)==2:server.run(transport='stdio')
    else:asyncio.run(client())
