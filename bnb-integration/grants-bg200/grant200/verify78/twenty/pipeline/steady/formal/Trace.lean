import Ranges

/- For position computation only the byte lengths of canonical rows are needed.
   Pack length and disposition in one Nat. Declined rows are even. -/
namespace RangeTrace

def run : IO Unit := do
  let some path ← IO.getEnv "RANGE_TRACE" | throw (IO.userError "set RANGE_TRACE")
  let h ← IO.FS.Handle.mk path .read
  repeat
    let line ← h.getLine
    if line.isEmpty then break
    match (line.trimAscii.toString.splitOn " ").map String.toNat! with
    | pos :: rows =>
      let render := fun n : Nat => List.replicate (n/2) (0 : UInt8)
      let plan := Ranges.scan render (fun n => n%2 == 1) pos false Ranges.initial rows
      let spans := ((plan.rev.map Ranges.encode).map Ranges.decode).reverse.map (fun z => toString z.lo ++ ":" ++ toString z.hi)
      IO.println (String.intercalate "," spans)
    | _ => throw (IO.userError "expected input start")

#eval run
end RangeTrace
