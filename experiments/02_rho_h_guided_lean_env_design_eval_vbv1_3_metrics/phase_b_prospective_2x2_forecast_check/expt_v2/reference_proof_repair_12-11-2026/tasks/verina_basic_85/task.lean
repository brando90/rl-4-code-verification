-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def reverse_precond (a : Array Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux
def reverse_core (arr : Array Int) (i : Nat) : Array Int :=
  if i < arr.size / 2 then
    let j := arr.size - 1 - i
    let temp := arr[i]!
    let arr' := arr.set! i (arr[j]!)
    let arr'' := arr'.set! j temp
    reverse_core arr'' (i + 1)
  else
    arr
-- !benchmark @end code_aux


def reverse (a : Array Int) (h_precond : reverse_precond (a)) : Array Int :=
  -- !benchmark @start code
  reverse_core a 0
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def reverse_postcond (a : Array Int) (result: Array Int) (h_precond : reverse_precond (a)) :=
  -- !benchmark @start postcond
  (result.size = a.size) ∧ (∀ i : Nat, i < a.size → result[i]! = a[a.size - 1 - i]!)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
@[simp] theorem forall_lt_succ_aux (n : Nat) (P : Nat → Prop) :
    (∀ x, x < n + 1 → P x) ↔ (P n ∧ ∀ x, x < n → P x) := by
  constructor
  · intro h
    exact ⟨h n (by omega), fun x hx => h x (by omega)⟩
  · rintro ⟨hn, h⟩ x hx
    by_cases hxn : x = n
    · exact hxn ▸ hn
    · exact h x (by omega)

@[simp] theorem exists_lt_succ_aux (n : Nat) (P : Nat → Prop) :
    (∃ x, x < n + 1 ∧ P x) ↔ (P n ∨ ∃ x, x < n ∧ P x) := by
  constructor
  · rintro ⟨x, hx, hp⟩
    by_cases h : x = n
    · exact Or.inl (h ▸ hp)
    · exact Or.inr ⟨x, by omega, hp⟩
  · rintro (hp | ⟨x, hx, hp⟩)
    · exact ⟨n, by omega, hp⟩
    · exact ⟨x, by omega, hp⟩

theorem set!_get!_aux (arr : Array Int) (i k : Nat) (v : Int) :
    (arr.set! i v)[k]! = if i = k ∧ i < arr.size then v else arr[k]! := by
  simp only [Array.set!_eq_setIfInBounds]
  by_cases hk : k < arr.size
  · rw [getElem!_pos (arr.setIfInBounds i v) k (by simpa using hk), getElem!_pos arr k hk,
      Array.getElem_setIfInBounds hk]
    by_cases h : i = k <;> simp [h, hk]
  · rw [getElem!_neg (arr.setIfInBounds i v) k (by simpa using hk), getElem!_neg arr k hk]
    split
    · omega
    · rfl

theorem reverse_core_spec_aux (arr : Array Int) (i : Nat) :
    (reverse_core arr i).size = arr.size ∧
    ∀ k, (reverse_core arr i)[k]! =
      if i ≤ k ∧ k < arr.size - i then arr[arr.size - 1 - k]! else arr[k]! := by
  induction arr, i using reverse_core.induct with
  | case1 arr i hi j temp arr' arr'' ih =>
    rw [reverse_core, if_pos hi]
    simp only []
    have hs' : arr'.size = arr.size := by simp [arr']
    have hs'' : arr''.size = arr.size := by simp [arr'', hs']
    have hget : ∀ k, arr''[k]! =
        if j = k then arr[i]! else if i = k then arr[j]! else arr[k]! := by
      intro k
      simp only [arr'', arr', temp]
      rw [set!_get!_aux, set!_get!_aux]
      by_cases h1 : j = k
      · simp only [h1, if_true]; split <;> simp_all <;> omega
      · simp only [h1, if_false]; split <;> simp_all <;> omega
    obtain ⟨ih1, ih2⟩ := ih
    refine ⟨by rw [ih1, hs''], fun k => ?_⟩
    have hj : j = arr.size - 1 - i := rfl
    rw [ih2, hs'', hget (arr.size - 1 - k), hget k]
    by_cases c1 : i + 1 ≤ k ∧ k < arr.size - (i + 1)
    · rw [if_pos c1, if_neg (by omega), if_neg (by omega), if_pos (by omega)]
    · rw [if_neg c1]
      by_cases c2 : k = i
      · subst c2
        rw [if_neg (by omega), if_pos rfl, if_pos (by omega), hj]
      · by_cases c3 : k = j
        · rw [if_pos (by omega), if_pos (by omega)]
          congr 1; omega
        · rw [if_neg (by omega), if_neg (by omega), if_neg (by omega)]
  | case2 arr i hi =>
    rw [reverse_core, if_neg hi]
    refine ⟨rfl, fun k => ?_⟩
    by_cases c : i ≤ k ∧ k < arr.size - i
    · rw [if_pos c]; congr 1; omega
    · rw [if_neg c]

-- !benchmark @end proof_aux


theorem reverse_spec_satisfied (a: Array Int) (h_precond : reverse_precond (a)) :
    reverse_postcond (a) (reverse (a) h_precond) h_precond := by
  -- !benchmark @start proof
  refine ⟨(reverse_core_spec_aux a 0).1, fun k hk => ?_⟩
  show (reverse_core a 0)[k]! = _
  rw [(reverse_core_spec_aux a 0).2 k, if_pos (by omega)]
  -- !benchmark @end proof
