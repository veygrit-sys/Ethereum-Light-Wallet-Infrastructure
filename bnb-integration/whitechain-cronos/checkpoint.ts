// An externally supplied trusted post-migration checkpoint is mandatory.
// Matching a checkpoint is not a proof of current state or finality.
import { createReader, networks, type Network, type Transport } from '../sdk.ts';
type Anchor = {chainId:number,number:string,hash:string,stateRoot:string};
const hash = (v:unknown) => typeof v==='string' && /^0x[0-9a-f]{64}$/i.test(v);
export async function matchWhitechainCheckpoint(network:Network, transport:Transport, anchor:Anchor|null) {
  if (network !== 'whitechain' && network !== 'whitechain-sepolia') throw Error('Whitechain required');
  if (!anchor || anchor.chainId !== networks[network].chainId ||
      typeof anchor.number !== 'string' || !/^0x(?:0|[1-9a-f][0-9a-f]*)$/i.test(anchor.number) ||
      !hash(anchor.hash) || !hash(anchor.stateRoot)) throw Error('trusted checkpoint required');
  const reader=createReader(network,transport);
  const block=await reader.read('eth_getBlockByNumber',[anchor.number,false]) as Record<string,unknown>|null;
  if (!block || block.number !== anchor.number || block.hash !== anchor.hash ||
      block.stateRoot !== anchor.stateRoot) throw Error('checkpoint mismatch');
  return {chainId:anchor.chainId,checkpoint:anchor.number,status:'checkpoint_matched',verifiedBalance:null} as const;
}
