-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def maxSubarraySum_precond (numbers : List Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def maxSubarraySum (numbers : List Int) (h_precond : maxSubarraySum_precond (numbers)) : Int :=
  -- !benchmark @start code
  let rec isAllNegative : List Int → Bool
    | [] => true
    | x :: xs => if x >= 0 then false else isAllNegative xs

  let rec findMaxProduct : List Int → Int → Int → Int
    | [], currMax, _ => currMax
    | [x], currMax, _ => max currMax x
    | x :: y :: rest, currMax, currSum =>
        let newSum := max y (currSum + y)
        let newMax := max currMax newSum
        findMaxProduct (y :: rest) newMax newSum

  let handleList : List Int → Nat
    | [] => 0
    | xs =>
        if isAllNegative xs then
          0
        else
          match xs with
          | [] => 0
          | x :: rest =>
              let initialMax := max 0 x
              let startSum := max 0 x
              let result := findMaxProduct (x :: rest) initialMax startSum
              result.toNat

  handleList numbers
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def maxSubarraySum_postcond (numbers : List Int) (result: Int) (h_precond : maxSubarraySum_precond (numbers)) : Prop :=
  -- !benchmark @start postcond
  let subArraySums :=
    List.range (numbers.length + 1) |>.flatMap (fun start =>
      List.range (numbers.length - start + 1) |>.map (fun len =>
        numbers.drop start |>.take len |>.sum))
  subArraySums.contains result ∧ subArraySums.all (· ≤ result)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

@[simp] private def prefixBest : List Int → Int
  | [] => 0
  | x :: xs => max 0 (x + prefixBest xs)

@[simp] private def subarrayBest : List Int → Int
  | [] => 0
  | x :: xs => max (prefixBest (x :: xs)) (subarrayBest xs)

private theorem prefixBest_nonneg (xs : List Int) : 0 ≤ prefixBest xs := by
  cases xs with
  | nil => exact Int.le_refl 0
  | cons x xs => exact Int.le_max_left _ _

private theorem prefixBest_le_subarrayBest (xs : List Int) :
    prefixBest xs ≤ subarrayBest xs := by
  cases xs with
  | nil => exact Int.le_refl 0
  | cons x xs => exact Int.le_max_left _ _

private theorem subarrayBest_nonneg (xs : List Int) : 0 ≤ subarrayBest xs := by
  have := prefixBest_nonneg xs
  have := prefixBest_le_subarrayBest xs
  omega

private theorem take_sum_le_prefixBest (xs : List Int) (n : Nat) :
    (xs.take n).sum ≤ prefixBest xs := by
  induction xs generalizing n with
  | nil => simp [prefixBest]
  | cons x xs ih =>
    cases n with
    | zero => simpa only [List.take_zero, List.sum_nil] using prefixBest_nonneg (x :: xs)
    | succ n =>
      have := ih n
      simp only [List.take_succ_cons, List.sum_cons, prefixBest]
      omega

private theorem prefixBest_attained (xs : List Int) :
    ∃ n, n ≤ xs.length ∧ (xs.take n).sum = prefixBest xs := by
  induction xs with
  | nil => exact ⟨0, by simp, rfl⟩
  | cons x xs ih =>
    obtain ⟨n, hn, he⟩ := ih
    by_cases h : 0 ≤ x + prefixBest xs
    · refine ⟨n + 1, by simp only [List.length_cons]; omega, ?_⟩
      simp only [List.take_succ_cons, List.sum_cons, prefixBest, he, Int.max_eq_right h]
    · refine ⟨0, by omega, ?_⟩
      simp only [List.take_zero, List.sum_nil, prefixBest]
      omega

private theorem slice_sum_le_subarrayBest (xs : List Int) (start len : Nat) :
    ((xs.drop start).take len).sum ≤ subarrayBest xs := by
  induction xs generalizing start with
  | nil => simp [subarrayBest]
  | cons x xs ih =>
    cases start with
    | zero =>
      have := take_sum_le_prefixBest (x :: xs) len
      have := prefixBest_le_subarrayBest (x :: xs)
      simpa only [List.drop_zero] using Int.le_trans ‹_› ‹_›
    | succ start =>
      have := ih start
      simp only [List.drop_succ_cons, subarrayBest]
      omega

private theorem subarrayBest_attained (xs : List Int) :
    ∃ start len, start ≤ xs.length ∧ len ≤ xs.length - start ∧
      ((xs.drop start).take len).sum = subarrayBest xs := by
  induction xs with
  | nil => exact ⟨0, 0, by simp, by simp, rfl⟩
  | cons x xs ih =>
    by_cases h : subarrayBest xs ≤ prefixBest (x :: xs)
    · obtain ⟨n, hn, he⟩ := prefixBest_attained (x :: xs)
      refine ⟨0, n, by omega, by simpa only [Nat.sub_zero] using hn, ?_⟩
      simpa only [List.drop_zero, subarrayBest, Int.max_eq_left h] using he
    · obtain ⟨start, len, hs, hl, he⟩ := ih
      refine ⟨start + 1, len, by simp only [List.length_cons]; omega,
        by simp only [List.length_cons]; omega, ?_⟩
      simp only [List.drop_succ_cons, subarrayBest]
      rw [Int.max_eq_right (by omega)]
      exact he

private theorem negative_best (xs : List Int)
    (h : maxSubarraySum.isAllNegative xs = true) :
    prefixBest xs = 0 ∧ subarrayBest xs = 0 := by
  induction xs with
  | nil => exact ⟨rfl, rfl⟩
  | cons x xs ih =>
    simp only [maxSubarraySum.isAllNegative] at h
    split at h
    · contradiction
    · obtain ⟨hp, hb⟩ := ih h
      simp only [prefixBest, subarrayBest, hp, hb]
      constructor <;> omega

private theorem findMaxProduct_value (xs : List Int) (x m s : Int)
    (hxm : x ≤ s) (hsm : s ≤ m) (hm : 0 ≤ m) :
    maxSubarraySum.findMaxProduct (x :: xs) m s =
      max m (max (s + prefixBest xs) (subarrayBest xs)) := by
  induction xs generalizing x m s with
  | nil =>
    simp only [maxSubarraySum.findMaxProduct, prefixBest, subarrayBest]
    omega
  | cons y ys ih =>
    simp only [maxSubarraySum.findMaxProduct]
    rw [ih y (max m (max y (s + y))) (max y (s + y))
      (by omega) (by omega) (by omega)]
    have := prefixBest_nonneg ys
    simp only [prefixBest, subarrayBest]
    omega

private theorem maxSubarraySum_value (xs : List Int)
    (h : maxSubarraySum_precond xs) : maxSubarraySum xs h = subarrayBest xs := by
  cases xs with
  | nil => rfl
  | cons x xs =>
    unfold maxSubarraySum
    dsimp only
    split
    · have hn := negative_best (x :: xs) ‹_›
      rw [hn.2]
      rfl
    · rw [findMaxProduct_value xs x (max 0 x) (max 0 x)
        (by omega) (by omega) (by omega)]
      have := prefixBest_nonneg xs
      have := prefixBest_le_subarrayBest xs
      have := subarrayBest_nonneg xs
      simp only [Int.ofNat_toNat, subarrayBest, prefixBest]
      omega


@[simp ↓] private theorem postcond_iff_best (xs : List Int) (result : Int)
    (h : maxSubarraySum_precond xs) :
    maxSubarraySum_postcond xs result h ↔ result = subarrayBest xs := by
  have best_mem : subarrayBest xs ∈
      (List.range (xs.length + 1)).flatMap (fun start =>
        (List.range (xs.length - start + 1)).map (fun len =>
          ((xs.drop start).take len).sum)) := by
    obtain ⟨start, len, hs, hl, he⟩ := subarrayBest_attained xs
    apply List.mem_flatMap.mpr
    refine ⟨start, List.mem_range.mpr (by omega), ?_⟩
    exact List.mem_map.mpr ⟨len, List.mem_range.mpr (by omega), he⟩
  constructor
  · intro hp
    obtain ⟨hm, ha⟩ := hp
    have upper := List.all_eq_true.mp ha (subarrayBest xs) best_mem
    have hmem := List.contains_iff_mem.mp hm
    obtain ⟨start, _, hv⟩ := List.mem_flatMap.mp hmem
    obtain ⟨len, _, he⟩ := List.mem_map.mp hv
    have lower := slice_sum_le_subarrayBest xs start len
    have : subarrayBest xs ≤ result := of_decide_eq_true upper
    omega
  · intro he
    subst result
    constructor
    · exact List.contains_iff_mem.mpr best_mem
    · apply List.all_eq_true.mpr
      intro v hv
      obtain ⟨start, _, hv⟩ := List.mem_flatMap.mp hv
      obtain ⟨len, _, rfl⟩ := List.mem_map.mp hv
      exact decide_eq_true (slice_sum_le_subarrayBest xs start len)

attribute [local simp] Int.max_def

-- !benchmark @end proof_aux


theorem maxSubarraySum_spec_satisfied (numbers: List Int) (h_precond : maxSubarraySum_precond (numbers)) :
    maxSubarraySum_postcond (numbers) (maxSubarraySum (numbers) h_precond) h_precond := by
  -- !benchmark @start proof
  apply (postcond_iff_best numbers _ h_precond).mpr
  exact maxSubarraySum_value numbers h_precond
  -- !benchmark @end proof


