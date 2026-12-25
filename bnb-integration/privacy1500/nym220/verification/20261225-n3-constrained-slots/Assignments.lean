import Std

namespace OperationAssignment

def AllowedAllocation {Slot Operation : Type}
    (eligible : Slot → Operation → Prop) (f : Slot → Option Operation) : Prop :=
  ∀ s o, f s = some o → eligible s o

/-- A set of distinct operations can receive unlisted direct attempts exactly
when it admits distinct eligible slots. A slot can be left unused. -/
theorem allocation_iff_matching {Slot Operation Targets : Type}
    (eligible : Slot → Operation → Prop) (operation : Targets → Operation)
    (distinct : ∀ {a b}, operation a = operation b → a = b) :
    (∃ f : Slot → Option Operation, AllowedAllocation eligible f ∧
      ∀ target, ∃ slot, f slot = some (operation target)) ↔
    (∃ choose : Targets → Slot, (∀ {a b}, choose a = choose b → a = b) ∧
      ∀ target, eligible (choose target) (operation target)) := by
  classical
  constructor
  · rintro ⟨f, hf, covered⟩
    refine ⟨fun t => Classical.choose (covered t), ?_, ?_⟩
    · intro a b hab
      have ha := Classical.choose_spec (covered a)
      have hb := Classical.choose_spec (covered b)
      change Classical.choose (covered a) = Classical.choose (covered b) at hab
      exact distinct (Option.some.inj (ha.symm.trans ((congrArg f hab).trans hb)))
    · intro t
      exact hf _ _ (Classical.choose_spec (covered t))
  · rintro ⟨choose, hinj, allEligible⟩
    let allocate (s : Slot) : Option Operation :=
      if h : ∃ t, choose t = s then some (operation (Classical.choose h)) else none
    refine ⟨allocate, ?_, ?_⟩
    · intro s o h
      unfold allocate at h
      split at h
      next hs =>
        rw [← Option.some.inj h]
        exact (congrArg (fun slot => eligible slot (operation (Classical.choose hs)))
          (Classical.choose_spec hs)).mp (allEligible _)
      next => contradiction
    · intro t
      have hs : ∃ u, choose u = choose t := ⟨t, rfl⟩
      have ht := hinj (Classical.choose_spec hs)
      exact ⟨choose t, by simp [allocate, dif_pos hs, ht]⟩

#print axioms allocation_iff_matching

end OperationAssignment
