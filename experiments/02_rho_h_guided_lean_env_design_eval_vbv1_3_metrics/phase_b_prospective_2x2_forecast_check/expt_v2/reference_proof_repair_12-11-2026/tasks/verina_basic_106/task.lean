-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def arraySum_precond (a : Array Int) (b : Array Int) : Prop :=
  -- !benchmark @start precond
  a.size = b.size
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def arraySum (a : Array Int) (b : Array Int) (h_precond : arraySum_precond (a) (b)) : Array Int :=
  -- !benchmark @start code
  if a.size ≠ b.size then
    panic! "Array lengths mismatch"
  else
    let n := a.size;
    let c := Array.mkArray n 0;
    let rec loop (i : Nat) (c : Array Int) : Array Int :=
      if i < n then
        let c' := c.set! i (a[i]! + b[i]!);
        loop (i + 1) c'
      else c;
    loop 0 c
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def arraySum_postcond (a : Array Int) (b : Array Int) (result: Array Int) (h_precond : arraySum_precond (a) (b)) :=
  -- !benchmark @start postcond
  (result.size = a.size) ∧ (∀ i : Nat, i < a.size → a[i]! + b[i]! = result[i]!)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
theorem arraySum_loop_spec (a b : Array Int) (n : Nat) :
    ∀ (k i : Nat) (c : Array Int), n - i = k → c.size = n →
      (arraySum.loop a b n i c).size = n ∧
      ∀ j, j < n → (arraySum.loop a b n i c)[j]! = if j < i then c[j]! else a[j]! + b[j]! := by
  intro k
  induction k with
  | zero =>
    intro i c hk hc
    rw [arraySum.loop]
    have hni : ¬ i < n := by omega
    simp only [hni, if_false]
    refine ⟨hc, ?_⟩
    intro j hj
    have : j < i := by omega
    simp [this]
  | succ k ih =>
    intro i c hk hc
    rw [arraySum.loop]
    have hni : i < n := by omega
    simp only [hni, if_true]
    have hs : (c.set! i (a[i]! + b[i]!)).size = n := by
      simp [Array.set!, hc]
    obtain ⟨h1, h2⟩ := ih (i + 1) _ (by omega) hs
    refine ⟨h1, ?_⟩
    intro j hj
    rw [h2 j hj]
    have hjc : j < c.size := by omega
    have hic : i < c.size := by omega
    by_cases hji : j = i
    · subst hji
      have : j < j + 1 := by omega
      simp only [this, if_true]
      have : ¬ j < j := by omega
      simp only [this, if_false]
      simp [Array.set!, Array.setIfInBounds, hjc]
    · by_cases hlt : j < i
      · have : j < i + 1 := by omega
        simp only [this, hlt, if_true]
        simp [Array.set!, Array.setIfInBounds, hic, hjc, Array.getElem_set, Ne.symm hji]
      · have : ¬ j < i + 1 := by omega
        simp only [this, hlt, if_false]
-- !benchmark @end proof_aux


theorem arraySum_spec_satisfied (a: Array Int) (b: Array Int) (h_precond : arraySum_precond (a) (b)) :
    arraySum_postcond (a) (b) (arraySum (a) (b) h_precond) h_precond := by
  -- !benchmark @start proof
  unfold arraySum_postcond arraySum
  have hab : ¬ a.size ≠ b.size := by simpa using h_precond
  simp only [hab, if_false]
  have hc : (Array.mkArray a.size (0:Int)).size = a.size := by simp [Array.mkArray]
  obtain ⟨h1, h2⟩ := arraySum_loop_spec a b a.size _ 0 _ rfl hc
  refine ⟨h1, ?_⟩
  intro i hi
  rw [h2 i hi]
  simp
  -- !benchmark @end proof
