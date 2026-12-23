import Cache.Hashing
open Lean System Cache Cache.Hashing Cache.IO
def main (args : List String) : IO Unit := CacheM.run do
  let mut roots : Std.HashMap Name FilePath := ∅
  for s in args do
    let mod := s.toName
    let path ← Lean.findLean (← read).srcSearchPath mod
    roots := roots.insert mod path
  let memo ← getHashMemo roots
  let needed ← memo.filterByRootModules roots.keys
  for (mod, h) in needed.toList do
    let ds := memo.depsMap[mod]?.getD #[]
    IO.println s!"{mod}\t{h.asLTar}\t{String.intercalate "," (ds.toList.map toString)}"
