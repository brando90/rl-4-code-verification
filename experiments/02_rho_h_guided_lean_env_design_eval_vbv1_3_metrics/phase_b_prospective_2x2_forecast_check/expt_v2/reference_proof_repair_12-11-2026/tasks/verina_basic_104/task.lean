-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start task_aux
structure Map (K V : Type) [BEq K] [BEq V] where
  entries : List (K × V)
deriving Inhabited

instance  (K V : Type) [BEq K] [BEq V] : BEq (Map K V) where
  beq m1 m2 := List.length m1.entries = List.length m2.entries ∧ List.beq m1.entries m2.entries

def empty {K V : Type} [BEq K] [BEq V] : Map K V := ⟨[]⟩

def insert {K V : Type} [BEq K] [BEq V] (m : Map K V) (k : K) (v : V) : Map K V :=
  let entries := m.entries.filter (fun p => ¬(p.1 == k)) ++ [(k, v)]
  ⟨entries⟩

-- !benchmark @end task_aux

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def update_map_precond (m1 : Map Int Int) (m2 : Map Int Int) : Prop :=
  -- !benchmark @start precond
  -- Both maps must have unique keys
  List.Nodup (m1.entries.map Prod.fst) ∧ List.Nodup (m2.entries.map Prod.fst)
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def update_map (m1 : Map Int Int) (m2 : Map Int Int) (h_precond : update_map_precond (m1) (m2)) : Map Int Int :=
  -- !benchmark @start code
  let foldFn := fun (acc : Map Int Int) (entry : Int × Int) =>
    insert acc entry.1 entry.2
  let updated := m2.entries.foldl foldFn m1
  ⟨updated.entries.mergeSort (fun a b => a.1 ≤ b.1)⟩
  -- !benchmark @end code


-- !benchmark @start postcond_aux
def find? {K V : Type} [BEq K] [BEq V] (m : Map K V) (k : K) : Option V :=
  m.entries.find? (fun p => p.1 == k) |>.map (·.2)
-- !benchmark @end postcond_aux


@[reducible, simp]
def update_map_postcond (m1 : Map Int Int) (m2 : Map Int Int) (result: Map Int Int) (h_precond : update_map_precond (m1) (m2)) : Prop :=
  -- !benchmark @start postcond
  List.Pairwise (fun a b => a.1 ≤ b.1) result.entries ∧
  m2.entries.all (fun x => find? result x.1 = some x.2) ∧
  m1.entries.all (fun x =>
    match find? m2 x.1 with
    | some _ => true
    | none => find? result x.1 = some x.2
  ) ∧
  result.entries.all (fun x =>
    match find? m1 x.1 with
    | some v => match find? m2 x.1 with
      | some v' => x.2 = v'
      | none => x.2 = v
    | none => find? m2 x.1 = some x.2
  )
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

@[simp] theorem ub104_find_entries (l : List (Int × Int)) (k : Int) :
    find? (⟨l⟩ : Map Int Int) k = (l.find? (fun p => p.1 == k)).map (·.2) := rfl

theorem ub104_findA (l : List (Int × Int)) (k v : Int) (hn : (l.map Prod.fst).Nodup)
    (hm : (k, v) ∈ l) : (l.find? (fun p => p.1 == k)).map (·.2) = some v := by
  induction l with
  | nil => simp at hm
  | cons x t ih =>
    obtain ⟨a, b⟩ := x
    simp only [List.map_cons, List.nodup_cons] at hn
    rcases List.mem_cons.mp hm with h | h
    · cases h; simp
    · have hk : k ∈ t.map Prod.fst := List.mem_map.mpr ⟨(k, v), h, rfl⟩
      have hne : a ≠ k := fun e => hn.1 (e ▸ hk)
      have hb : (a == k) = false := by simpa using hne
      rw [List.find?_cons, hb]
      exact ih hn.2 h

theorem ub104_findB (l : List (Int × Int)) (k : Int) (hk : k ∉ l.map Prod.fst) :
    (l.find? (fun p => p.1 == k)).map (·.2) = none := by
  induction l with
  | nil => simp
  | cons x t ih =>
    obtain ⟨a, b⟩ := x
    simp only [List.map_cons, List.mem_cons, not_or] at hk
    have hb : (a == k) = false := by simpa using (fun e => hk.1 e.symm)
    rw [List.find?_cons]
    simp only [hb]
    exact ih hk.2

theorem ub104_ins_mem (acc : Map Int Int) (k v : Int) (q : Int × Int) :
    q ∈ (insert acc k v).entries ↔ ((q ∈ acc.entries ∧ q.1 ≠ k) ∨ q = (k, v)) := by
  simp [_root_.insert, List.mem_append, List.mem_filter]

theorem ub104_ins_nodup (acc : Map Int Int) (k v : Int) (h : (acc.entries.map Prod.fst).Nodup) :
    ((insert acc k v).entries.map Prod.fst).Nodup := by
  simp only [_root_.insert, List.map_append, List.map_cons, List.map_nil]
  rw [List.nodup_append]
  refine ⟨(List.filter_sublist).map Prod.fst |>.nodup h, by simp, ?_⟩
  intro a ha b hb
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hb
  subst hb
  obtain ⟨p, hp, rfl⟩ := List.mem_map.mp ha
  have := (List.mem_filter.mp hp).2
  intro e; subst e; simp at this

theorem ub104_fold (es : List (Int × Int)) : ∀ (acc : Map Int Int),
    (acc.entries.map Prod.fst).Nodup → (es.map Prod.fst).Nodup →
    (((es.foldl (fun (acc : Map Int Int) (entry : Int × Int) => insert acc entry.1 entry.2) acc).entries.map Prod.fst).Nodup ∧
     ∀ q, q ∈ (es.foldl (fun (acc : Map Int Int) (entry : Int × Int) => insert acc entry.1 entry.2) acc).entries ↔
       (q ∈ es ∨ (q ∈ acc.entries ∧ q.1 ∉ es.map Prod.fst))) := by
  induction es with
  | nil => intro acc h _; simpa using h
  | cons x t ih =>
    intro acc h hes
    simp only [List.map_cons, List.nodup_cons] at hes
    obtain ⟨ih1, ih2⟩ := ih (insert acc x.1 x.2) (ub104_ins_nodup acc x.1 x.2 h) hes.2
    refine ⟨ih1, ?_⟩
    intro q
    rw [List.foldl_cons, ih2 q, ub104_ins_mem]
    simp only [List.mem_cons, List.map_cons]
    constructor
    · rintro (h1 | ⟨(⟨h2, h3⟩ | h2), h4⟩)
      · exact Or.inl (Or.inr h1)
      · exact Or.inr ⟨h2, by
          rintro (e | e)
          · exact h3 e
          · exact h4 e⟩
      · exact Or.inl (Or.inl h2)
    · rintro ((h1 | h1) | ⟨h2, h3⟩)
      · subst h1
        exact Or.inr ⟨Or.inr rfl, hes.1⟩
      · exact Or.inl h1
      · exact Or.inr ⟨Or.inl ⟨h2, fun e => h3 (Or.inl e)⟩, fun e => h3 (Or.inr e)⟩

-- !benchmark @end proof_aux


theorem update_map_spec_satisfied (m1: Map Int Int) (m2: Map Int Int) (h_precond : update_map_precond (m1) (m2)) :
    update_map_postcond (m1) (m2) (update_map (m1) (m2) h_precond) h_precond := by
  -- !benchmark @start proof
  obtain ⟨hn1, hn2⟩ := h_precond
  obtain ⟨hL1, hL2⟩ := ub104_fold m2.entries m1 hn1 hn2
  have hperm := List.mergeSort_perm
    (m2.entries.foldl (fun (acc : Map Int Int) (entry : Int × Int) => insert acc entry.1 entry.2) m1).entries
    (fun a b => decide (a.1 ≤ b.1))
  have hmem : ∀ q, q ∈ (update_map m1 m2 ⟨hn1, hn2⟩).entries ↔
      (q ∈ m2.entries ∨ (q ∈ m1.entries ∧ q.1 ∉ m2.entries.map Prod.fst)) := by
    intro q
    rw [← hL2 q]
    exact hperm.mem_iff
  have hnod : ((update_map m1 m2 ⟨hn1, hn2⟩).entries.map Prod.fst).Nodup :=
    (hperm.map Prod.fst).nodup_iff.mpr hL1
  have hnone : ∀ (l : List (Int × Int)) (k : Int), (l.map Prod.fst).Nodup →
      (l.find? (fun p => p.1 == k)).map (·.2) = none → k ∉ l.map Prod.fst := by
    intro l k hl h hk
    obtain ⟨⟨a, b⟩, hp, e⟩ := List.mem_map.mp hk
    simp only at e
    subst e
    rw [ub104_findA l a b hl hp] at h
    cases h
  refine ⟨?_, ?_, ?_, ?_⟩
  · have := List.sorted_mergeSort (le := fun (a b : Int × Int) => decide (a.1 ≤ b.1))
      (fun a b c h1 h2 => by simp only [decide_eq_true_eq] at *; omega)
      (fun a b => by simp only [Bool.or_eq_true, decide_eq_true_eq]; omega)
      (m2.entries.foldl (fun (acc : Map Int Int) (entry : Int × Int) => insert acc entry.1 entry.2) m1).entries
    simpa using this
  · rw [List.all_eq_true]
    intro x hx
    simp only [decide_eq_true_eq]
    exact ub104_findA _ x.1 x.2 hnod ((hmem x).mpr (Or.inl hx))
  · rw [List.all_eq_true]
    intro x hx
    show (match find? m2 x.1 with | some _ => true | none => decide (find? _ x.1 = some x.2)) = true
    cases h2 : find? m2 x.1 with
    | some _ => rfl
    | none =>
      have hk := hnone m2.entries x.1 hn2 h2
      simp only [decide_eq_true_eq]
      exact ub104_findA _ x.1 x.2 hnod ((hmem x).mpr (Or.inr ⟨hx, hk⟩))
  · rw [List.all_eq_true]
    intro x hx
    rcases (hmem x).mp hx with h | ⟨h, hk⟩
    · have e2 : find? m2 x.1 = some x.2 := ub104_findA _ x.1 x.2 hn2 h
      rw [e2]
      cases find? m1 x.1 <;> simp
    · have e1 : find? m1 x.1 = some x.2 := ub104_findA _ x.1 x.2 hn1 h
      have e2 : find? m2 x.1 = none := ub104_findB _ x.1 hk
      rw [e1, e2]
      simp
  -- !benchmark @end proof
