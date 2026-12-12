-- !benchmark @start import type=solution
import Mathlib.Data.List.Basic
-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def longestIncreasingSubsequence_precond (nums : List Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def longestIncreasingSubsequence (nums : List Int) (h_precond : longestIncreasingSubsequence_precond (nums)) : Nat :=
  -- !benchmark @start code
  let max2 (a : Nat) (b : Nat) : Nat :=
    if a > b then a else b

  let rec listLength (l : List Int) : Nat :=
    match l with
    | []      => 0
    | _ :: xs => 1 + listLength xs

  let rec helper (lst : List Int) (prev : Option Int) : Nat :=
    match lst with
    | [] => 0
    | h :: t =>
        let canTake : Bool :=
          if prev = none then true
          else if prev.get! < h then true else false
        let withTake : Nat :=
          if canTake then 1 + helper t (some h) else 0
        let withoutTake : Nat := helper t prev
        max2 withTake withoutTake

  let result := helper nums none
  result
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def longestIncreasingSubsequence_postcond (nums : List Int) (result: Nat) (h_precond : longestIncreasingSubsequence_precond (nums)) : Prop :=
  -- !benchmark @start postcond
  let allSubseq := (nums.foldl fun acc x => acc ++ acc.map (fun sub => x :: sub)) [[]] |>.map List.reverse
  let increasingSubseqLens := allSubseq.filter (fun l => List.Pairwise (· < ·) l) |>.map (·.length)
  increasingSubseqLens.contains result ∧ increasingSubseqLens.all (· ≤ result)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

theorem lis_fold_reverse (r s : List Int) :
    s ∈ (r.reverse.foldl (fun acc x => acc ++ acc.map (fun sub => x :: sub)) [[]]) ↔
      s.Sublist r := by
  induction r generalizing s with
  | nil => simp
  | cons x r ih =>
    simp only [List.reverse_cons, List.foldl_append, List.foldl_cons, List.foldl_nil,
      List.mem_append, List.mem_map, List.sublist_cons_iff]
    simpa only [ih, and_comm, eq_comm]

theorem lis_enumeration (nums s : List Int) :
    s ∈ ((nums.foldl (fun acc x => acc ++ acc.map (fun sub => x :: sub)) [[]]).map
      List.reverse) ↔ s.Sublist nums := by
  rw [List.mem_map]
  constructor
  · rintro ⟨r, hr, rfl⟩
    have h := (lis_fold_reverse nums.reverse r).mp (by simpa using hr)
    simpa using h.reverse
  · intro hs
    refine ⟨s.reverse, ?_, List.reverse_reverse s⟩
    simpa using (lis_fold_reverse nums.reverse s.reverse).mpr hs.reverse

def lisAllowed (prev : Option Int) (x : Int) : Prop :=
  match prev with
  | none => True
  | some p => p < x

instance (prev : Option Int) (x : Int) : Decidable (lisAllowed prev x) := by
  cases prev <;> unfold lisAllowed <;> infer_instance

def lisValid (prev : Option Int) (s : List Int) : Prop :=
  s.Pairwise (· < ·) ∧ ∀ x ∈ s, lisAllowed prev x

theorem lis_valid_nil (prev : Option Int) : lisValid prev [] := by
  simp [lisValid]

theorem lis_valid_cons (prev : Option Int) (x : Int) (s : List Int) :
    lisValid prev (x :: s) ↔ lisAllowed prev x ∧ lisValid (some x) s := by
  constructor
  · rintro ⟨hp, hb⟩
    exact ⟨hb x (by simp), (List.pairwise_cons.mp hp).2,
      (List.pairwise_cons.mp hp).1⟩
  · rintro ⟨hx, hp, hb⟩
    refine ⟨List.pairwise_cons.mpr ⟨hb, hp⟩, ?_⟩
    intro y hy
    rcases List.mem_cons.mp hy with rfl | hy
    · exact hx
    · cases prev with
      | none => trivial
      | some p => exact Int.lt_trans hx (hb y hy)

def lisBest (nums : List Int) (prev : Option Int) : Nat :=
  longestIncreasingSubsequence.helper (fun a b => if a > b then a else b) nums prev

theorem lis_best_nil (prev : Option Int) : lisBest [] prev = 0 := by
  simp [lisBest, longestIncreasingSubsequence.helper]

theorem lis_best_cons (x : Int) (xs : List Int) (prev : Option Int) :
    lisBest (x :: xs) prev =
      if lisAllowed prev x then max (1 + lisBest xs (some x)) (lisBest xs prev)
      else lisBest xs prev := by
  cases prev with
  | none =>
    simp [lisBest, longestIncreasingSubsequence.helper, lisAllowed, Nat.max_def]
    split <;> split <;> omega
  | some p =>
    by_cases h : p < x
    · simp [lisBest, longestIncreasingSubsequence.helper, lisAllowed, h, Nat.max_def]
      split <;> split <;> omega
    · simp [lisBest, longestIncreasingSubsequence.helper, lisAllowed, h]


theorem lis_best_bound (nums : List Int) (prev : Option Int) :
    ∀ s, s.Sublist nums → lisValid prev s → s.length ≤ lisBest nums prev := by
  induction nums generalizing prev with
  | nil =>
    intro s hs hv
    have : s = [] := List.sublist_nil.mp hs
    subst s
    simp [lis_best_nil]
  | cons x xs ih =>
    intro s hs hv
    rw [lis_best_cons]
    rcases List.sublist_cons_iff.mp hs with hs | ⟨t, rfl, ht⟩
    · have hb := ih prev s hs hv
      split
      · exact Nat.le_trans hb (Nat.le_max_right _ _)
      · exact hb
    · obtain ⟨hx, hv⟩ := (lis_valid_cons prev x t).mp hv
      rw [if_pos hx]
      have hb := ih (some x) t ht hv
      have hl : (x :: t).length ≤ 1 + lisBest xs (some x) := by
        simp only [List.length_cons]
        omega
      exact Nat.le_trans hl (Nat.le_max_left _ _)

theorem lis_best_attained (nums : List Int) (prev : Option Int) :
    ∃ s, s.Sublist nums ∧ lisValid prev s ∧ s.length = lisBest nums prev := by
  induction nums generalizing prev with
  | nil => exact ⟨[], List.Sublist.refl [], lis_valid_nil prev, (lis_best_nil prev).symm⟩
  | cons x xs ih =>
    obtain ⟨s, hs, hv, hl⟩ := ih prev
    rw [lis_best_cons]
    by_cases hx : lisAllowed prev x
    · rw [if_pos hx]
      obtain ⟨t, ht, htv, htl⟩ := ih (some x)
      by_cases hle : 1 + lisBest xs (some x) ≤ lisBest xs prev
      · rw [Nat.max_eq_right hle]
        exact ⟨s, hs.cons x, hv, hl⟩
      · rw [Nat.max_eq_left (by omega)]
        refine ⟨x :: t, ht.cons_cons x, (lis_valid_cons prev x t).mpr ⟨hx, htv⟩, ?_⟩
        simp only [List.length_cons, htl]
        omega
    · rw [if_neg hx]
      exact ⟨s, hs.cons x, hv, hl⟩


-- !benchmark @end proof_aux


theorem longestIncreasingSubsequence_spec_satisfied (nums: List Int) (h_precond : longestIncreasingSubsequence_precond (nums)) :
    longestIncreasingSubsequence_postcond (nums) (longestIncreasingSubsequence (nums) h_precond) h_precond := by
  -- !benchmark @start proof
  change longestIncreasingSubsequence_postcond nums (lisBest nums none) h_precond
  simp only [longestIncreasingSubsequence_postcond, List.contains_iff_mem,
    List.mem_map, List.mem_filter, decide_eq_true_eq, List.all_eq_true]
  constructor
  · obtain ⟨s, hs, hv, hl⟩ := lis_best_attained nums none
    exact ⟨s, ⟨List.mem_map.mp ((lis_enumeration nums s).mpr hs), hv.1⟩, hl⟩
  · intro n hn
    obtain ⟨s, ⟨hs, hv⟩, rfl⟩ := hn
    exact lis_best_bound nums none s ((lis_enumeration nums s).mp (List.mem_map.mpr hs))
      ⟨hv, by intro x hx; trivial⟩
  -- !benchmark @end proof


