-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def maxSubarraySum_precond (xs : List Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def maxSubarraySum (xs : List Int) (h_precond : maxSubarraySum_precond (xs)) : Int :=
  -- !benchmark @start code
  let rec helper (lst : List Int) (curMax : Int) (globalMax : Int) : Int :=
    match lst with
    | [] => globalMax
    | x :: rest =>
      let newCurMax := max x (curMax + x)
      let newGlobal := max globalMax newCurMax
      helper rest newCurMax newGlobal
  match xs with
  | [] => 0
  | x :: rest => helper rest x x
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def maxSubarraySum_postcond (xs : List Int) (result: Int) (h_precond : maxSubarraySum_precond (xs)) : Prop :=
  -- !benchmark @start postcond
  -- Find all possible subarrays and their sums
  let subarray_sums := List.range (xs.length + 1) |>.flatMap (fun start =>
    List.range' 1 (xs.length - start) |>.map (fun len =>
      ((xs.drop start).take len).sum
    ))

  -- Check if there exists a subarray with sum equal to result
  let has_result_subarray := subarray_sums.any (fun sum => sum == result)


  -- Check if result is the maximum among all subarray sums
  let is_maximum := subarray_sums.all (· ≤ result)

  match xs with
  | [] => result == 0
  | _ => has_result_subarray ∧ is_maximum
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

def VPrefix : List Int → Int → Prop
  | [], s => s = 0
  | x :: xs, s => s = 0 ∨ ∃ t, VPrefix xs t ∧ s = x + t

def VSegment : List Int → Int → Prop
  | [], _ => False
  | x :: xs, s => (∃ t, VPrefix xs t ∧ s = x + t) ∨ VSegment xs s

theorem vprefix_zero (xs : List Int) : VPrefix xs 0 := by
  cases xs <;> simp [VPrefix]

theorem vprefix_take (xs : List Int) (s : Int) :
    VPrefix xs s ↔ ∃ n, n ≤ xs.length ∧ (xs.take n).sum = s := by
  induction xs generalizing s with
  | nil => simp [VPrefix, eq_comm]
  | cons x xs ih =>
    constructor
    · intro h
      rcases h with h | ⟨t, ht, hs⟩
      · exact ⟨0, Nat.zero_le _, by simp [h]⟩
      · obtain ⟨n, hn, he⟩ := (ih t).mp ht
        exact ⟨n + 1, by simp; omega, by simp [he, hs]⟩
    · rintro ⟨n, hn, hs⟩
      cases n with
      | zero => exact Or.inl (by simpa using hs.symm)
      | succ n =>
        exact Or.inr ⟨(xs.take n).sum,
          (ih _).mpr ⟨n, by simpa using hn, rfl⟩, by simpa using hs.symm⟩

theorem vsegment_indices (xs : List Int) (s : Int) :
    VSegment xs s ↔ ∃ i n, i + n ≤ xs.length ∧ 0 < n ∧
      ((xs.drop i).take n).sum = s := by
  induction xs generalizing s with
  | nil => simp [VSegment]
  | cons x xs ih =>
    constructor
    · intro h
      rcases h with ⟨t, ht, hs⟩ | h
      · obtain ⟨n, hn, he⟩ := (vprefix_take xs t).mp ht
        exact ⟨0, n + 1, by simp; omega, by omega, by simp [he, hs]⟩
      · obtain ⟨i, n, hn, hp, he⟩ := (ih s).mp h
        exact ⟨i + 1, n, by simp; omega, hp, by simpa using he⟩
    · rintro ⟨i, n, hn, hp, he⟩
      cases i with
      | zero =>
        cases n with
        | zero => omega
        | succ n =>
          exact Or.inl ⟨(xs.take n).sum,
            (vprefix_take xs _).mpr ⟨n, by simp at hn; omega, rfl⟩,
            by simpa using he.symm⟩
      | succ i =>
        exact Or.inr ((ih s).mpr ⟨i, n, by simp at hn; omega, hp,
          by simpa using he⟩)

def VCandidate (xs : List Int) (c g s : Int) : Prop :=
  s = g ∨ (∃ t, VPrefix xs t ∧ s = c + t) ∨ VSegment xs s

theorem vhelper (xs : List Int) (c g : Int) (hcg : c ≤ g) :
    VCandidate xs c g (maxSubarraySum.helper xs c g) ∧
    ∀ s, VCandidate xs c g s → s ≤ maxSubarraySum.helper xs c g := by
  induction xs generalizing c g with
  | nil =>
    change VCandidate [] c g g ∧ ∀ s, VCandidate [] c g s → s ≤ g
    constructor
    · exact Or.inl rfl
    · rintro s (rfl | ⟨t, ht, rfl⟩ | h)
      · omega
      · change t = 0 at ht
        omega
      · contradiction
  | cons x xs ih =>
    let c' := max x (c + x)
    let g' := max g c'
    have hc' : x ≤ c' ∧ c + x ≤ c' :=
      ⟨Int.le_max_left _ _, Int.le_max_right _ _⟩
    have hg' : g ≤ g' ∧ c' ≤ g' :=
      ⟨Int.le_max_left _ _, Int.le_max_right _ _⟩
    have ec : c' = x ∨ c' = c + x := by
      dsimp [c']; rw [Int.max_def]; split <;> simp
    have eg : g' = g ∨ g' = c' := by
      dsimp [g']; rw [Int.max_def]; split <;> simp
    obtain ⟨hm, hb⟩ := ih c' g' hg'.2
    change VCandidate (x :: xs) c g (maxSubarraySum.helper xs c' g') ∧
      ∀ s, VCandidate (x :: xs) c g s → s ≤ maxSubarraySum.helper xs c' g'
    have lift : ∀ s, VCandidate xs c' g' s → VCandidate (x :: xs) c g s := by
      intro s h
      rcases h with rfl | ⟨t, ht, rfl⟩ | h
      · rcases eg with eg | eg
        · exact Or.inl eg
        · rcases ec with ec | ec
          · exact Or.inr (Or.inr (Or.inl ⟨0, vprefix_zero xs, by omega⟩))
          · exact Or.inr (Or.inl ⟨x, Or.inr ⟨0, vprefix_zero xs, by omega⟩,
              by omega⟩)
      · rcases ec with ec | ec
        · exact Or.inr (Or.inr (Or.inl ⟨t, ht, by omega⟩))
        · exact Or.inr (Or.inl ⟨x + t, Or.inr ⟨t, ht, rfl⟩, by omega⟩)
      · exact Or.inr (Or.inr (Or.inr h))
    refine ⟨lift _ hm, ?_⟩
    have bg := hb g' (Or.inl rfl)
    intro s h
    rcases h with rfl | ⟨t, ht, rfl⟩ | h
    · omega
    · rcases ht with rfl | ⟨u, hu, rfl⟩
      · omega
      · have b := hb (c' + u) (Or.inr (Or.inl ⟨u, hu, rfl⟩))
        omega
    · rcases h with ⟨t, ht, rfl⟩ | h
      · have b := hb (c' + t) (Or.inr (Or.inl ⟨t, ht, rfl⟩))
        omega
      · exact hb s (Or.inr (Or.inr h))

theorem vcorrect (xs : List Int) (h_precond : maxSubarraySum_precond xs) :
    maxSubarraySum_postcond xs (maxSubarraySum xs h_precond) h_precond := by
  cases xs with
  | nil => rfl
  | cons x xs =>
    obtain ⟨hm, hb⟩ := vhelper xs x x (Int.le_refl x)
    have equiv : ∀ s, VCandidate xs x x s ↔ VSegment (x :: xs) s := by
      intro s
      constructor
      · rintro (rfl | h | h)
        · exact Or.inl ⟨0, vprefix_zero xs, by omega⟩
        · exact Or.inl h
        · exact Or.inr h
      · rintro (h | h)
        · exact Or.inr (Or.inl h)
        · exact Or.inr (Or.inr h)
    obtain ⟨i, n, hn, hp, he⟩ :=
      (vsegment_indices (x :: xs) _).mp ((equiv _).mp hm)
    have bounds : ∀ i n, i + n ≤ (x :: xs).length → 0 < n →
        (((x :: xs).drop i).take n).sum ≤ maxSubarraySum.helper xs x x := by
      intro i n hn hp
      apply hb
      apply (equiv _).mpr
      exact (vsegment_indices (x :: xs) _).mpr ⟨i, n, hn, hp, rfl⟩
    simp only [List.length_cons] at hn bounds
    simp [maxSubarraySum, maxSubarraySum_postcond]
    constructor
    · exact ⟨i, by omega, n, ⟨by omega, by omega⟩, he⟩
    · intro i hi n hp hn
      exact bounds i n (by omega) (by omega)

theorem vpost_unique (xs : List Int) (a b : Int) (h : maxSubarraySum_precond xs)
    (ha : maxSubarraySum_postcond xs a h)
    (hb : maxSubarraySum_postcond xs b h) : a = b := by
  cases xs with
  | nil => simp [maxSubarraySum_postcond] at ha hb; omega
  | cons x xs =>
    simp only [maxSubarraySum_postcond, List.any_eq_true, List.all_eq_true,
      beq_iff_eq, decide_eq_true_eq] at ha hb
    obtain ⟨⟨u, hu, eu⟩, ba⟩ := ha
    obtain ⟨⟨v, hv, ev⟩, bb⟩ := hb
    have hab := bb u hu
    have hba := ba v hv
    omega

@[simp ↓] theorem vpostcond_iff (xs : List Int) (r : Int)
    (h : maxSubarraySum_precond xs) :
    maxSubarraySum_postcond xs r h ↔ r = maxSubarraySum xs h := by
  constructor
  · intro hr
    exact vpost_unique xs r _ h hr (vcorrect xs h)
  · rintro rfl
    exact vcorrect xs h

attribute [simp] maxSubarraySum maxSubarraySum.helper Int.max_def Int.min_def

-- !benchmark @end proof_aux


theorem maxSubarraySum_spec_satisfied (xs: List Int) (h_precond : maxSubarraySum_precond (xs)) :
    maxSubarraySum_postcond (xs) (maxSubarraySum (xs) h_precond) h_precond := by
  -- !benchmark @start proof
  exact vcorrect xs h_precond
  -- !benchmark @end proof


