import Index

/- Executable oracle for the native index. The same workload is checked under
   a forced collision route and a second route with multiple buckets. -/
namespace Trace
open ExactIndex

def collision : Routes := ⟨fun _ => 0,fun _ => 1,8⟩
def spread : Routes := ⟨fun i => (i-1) % 16,fun i => 1 + (i-1) % 7,8⟩

def applyOp (r : Routes) (t : Table) (k : Nat) (external commit : Bool) :
    Table × String :=
  let seen := findKey r t k
  let next := if !seen && commit then put r t k external else t
  let bit := fun b : Bool => if b then "1" else "0"
  (next,bit seen ++ bit (findKey r next k))

def cross : IO Unit := do
  let some path ← IO.getEnv "LEAN_TRACE_FILE" | throw (IO.userError "set LEAN_TRACE_FILE")
  let stdin ← IO.FS.Handle.mk path .read
  let mut a := blank
  let mut b := blank
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    match (line.trimAscii.toString.splitOn " ").map String.toNat! with
    | e::c::xs =>
      let i := label (xs.map Nat.toUInt8)
      let first := applyOp collision a i (e == 1) (c == 1)
      let second := applyOp spread b i (e == 1) (c == 1)
      if first.2 != second.2 then throw (IO.userError "routing mismatch")
      a := first.1
      b := second.1
      IO.println first.2
    | _ => throw (IO.userError "missing control flags")

#eval cross
end Trace
