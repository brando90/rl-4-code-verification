-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux
def countOnes (lst : List Char) : Nat :=
  lst.foldl (fun acc c => if c = '1' then acc + 1 else acc) 0
-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible]
def shortestBeautifulSubstring_precond (s : String) (k : Nat) : Prop :=
  -- !benchmark @start precond
  s.toList.all (fun c => c = '0' ∨ c = '1')
  -- !benchmark @end precond


-- !benchmark @start code_aux
def listToString (lst : List Char) : String :=
  String.mk lst
def isLexSmaller (a b : List Char) : Bool :=
  listToString a < listToString b
def allSubstrings (s : List Char) : List (List Char) :=
  let n := s.length
  (List.range n).flatMap (fun i =>
    (List.range (n - i)).map (fun j =>
      s.drop i |>.take (j + 1)))
-- !benchmark @end code_aux


def shortestBeautifulSubstring (s : String) (k : Nat) (h_precond : shortestBeautifulSubstring_precond (s) (k)) : String :=
  -- !benchmark @start code
  let chars := s.data
  let candidates := allSubstrings chars |>.filter (fun sub => countOnes sub = k)

  let compare (a b : List Char) : Bool :=
    a.length < b.length ∨ (a.length = b.length ∧ isLexSmaller a b)

  let best := candidates.foldl (fun acc cur =>
    match acc with
    | none => some cur
    | some best => if compare cur best then some cur else some best) none
  match best with
  | some b => listToString b
  | none => ""
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible]
def shortestBeautifulSubstring_postcond (s : String) (k : Nat) (result: String) (h_precond : shortestBeautifulSubstring_precond (s) (k)) : Prop :=
  -- !benchmark @start postcond
  let chars := s.data
  let substrings := (List.range chars.length).flatMap (fun i =>
    (List.range (chars.length - i + 1)).map (fun len =>
      chars.drop i |>.take len))
  let isBeautiful := fun sub => countOnes sub = k
  let beautiful := substrings.filter (fun sub => isBeautiful sub)
  let targets := beautiful.map (·.asString) |>.filter (fun s => s ≠ "")
  (result = "" ∧ targets = []) ∨
  (result ∈ targets ∧
   ∀ r ∈ targets, r.length > result.length ∨ (r.length = result.length ∧ result ≤ r))
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

def BeautyLE (a b : List Char) : Prop :=
  a.length < b.length ∨ (a.length = b.length ∧ String.mk a ≤ String.mk b)

def beautyStep (acc : Option (List Char)) (cur : List Char) : Option (List Char) :=
  match acc with
  | none => some cur
  | some best =>
    if (decide (cur.length < best.length ∨
      (cur.length = best.length ∧ isLexSmaller cur best))) then some cur else some best

theorem beauty_refl (a : List Char) : BeautyLE a a := by
  exact Or.inr ⟨rfl, String.le_refl _⟩

theorem beauty_trans {a b c : List Char} (h : BeautyLE a b) (g : BeautyLE b c) :
    BeautyLE a c := by
  rcases h with h | ⟨h, h'⟩ <;> rcases g with g | ⟨g, g'⟩
  · exact Or.inl (Nat.lt_trans h g)
  · exact Or.inl (by omega)
  · exact Or.inl (by omega)
  · exact Or.inr ⟨h.trans g, String.le_trans h' g'⟩

theorem beauty_step (a c : List Char) :
    ∃ d, beautyStep (some a) c = some d ∧
      (d = a ∨ d = c) ∧ BeautyLE d a ∧ BeautyLE d c := by
  simp only [beautyStep]
  split
  next h =>
    refine ⟨c, rfl, Or.inr rfl, ?_, beauty_refl c⟩
    simp only [decide_eq_true_eq, isLexSmaller, listToString] at h
    rcases h with h | ⟨h, h'⟩
    · exact Or.inl h
    · exact Or.inr ⟨h, String.not_lt.mp (String.lt_asymm h')⟩
  next h =>
    refine ⟨a, rfl, Or.inl rfl, beauty_refl a, ?_⟩
    simp only [decide_eq_true_eq, isLexSmaller, listToString] at h
    by_cases hlen : a.length < c.length
    · exact Or.inl hlen
    · have heq : a.length = c.length := by omega
      exact Or.inr ⟨heq, String.not_lt.mp (fun hc => h (Or.inr ⟨heq.symm, hc⟩))⟩

theorem beauty_fold (xs : List (List Char)) (a : List Char) :
    ∃ b, xs.foldl beautyStep (some a) = some b ∧
      b ∈ a :: xs ∧ ∀ r ∈ a :: xs, BeautyLE b r := by
  induction xs generalizing a with
  | nil => exact ⟨a, rfl, by simp, by simpa using beauty_refl a⟩
  | cons c xs ih =>
    obtain ⟨d, hd, hmem, hda, hdc⟩ := beauty_step a c
    obtain ⟨b, hb, hbm, hbr⟩ := ih d
    refine ⟨b, ?_, ?_, ?_⟩
    · simpa only [List.foldl_cons, hd] using hb
    · simp only [List.mem_cons] at hbm ⊢
      rcases hbm with rfl | hbm
      · rcases hmem with rfl | rfl <;> simp
      · exact Or.inr (Or.inr hbm)
    · intro r hr
      have hbd := hbr d (by simp)
      simp only [List.mem_cons] at hr
      rcases hr with rfl | rfl | hr
      · exact beauty_trans hbd hda
      · exact beauty_trans hbd hdc
      · exact hbr r (by simp [hr])

theorem substring_nonempty {s t : List Char} (h : t ∈ allSubstrings s) :
    String.mk t ≠ "" := by
  simp only [allSubstrings, List.mem_flatMap, List.mem_range, List.mem_map] at h
  obtain ⟨i, hi, j, hj, rfl⟩ := h
  intro he
  have hl := congrArg String.length he
  simp only [String.length_mk, String.length_empty, List.length_take, List.length_drop] at hl
  omega

theorem target_membership (s : List Char) (k : Nat) (r : String) :
    r ∈ ((((List.range s.length).flatMap (fun i =>
      (List.range (s.length - i + 1)).map (fun n => (s.drop i).take n))).filter
      (fun t => countOnes t = k)).map (·.asString) |>.filter (fun t => t ≠ "")) ↔
    ∃ t ∈ (allSubstrings s).filter (fun t => countOnes t = k), String.mk t = r := by
  simp only [List.mem_filter, List.mem_map, List.mem_flatMap, List.mem_range,
    decide_eq_true_eq, allSubstrings]
  constructor
  · rintro ⟨⟨t, ⟨⟨i, hi, n, hn, ht⟩, hk⟩, hr⟩, hne⟩
    have hn0 : n ≠ 0 := by
      intro he
      subst n
      simp only [List.take_zero] at ht
      subst t
      exact hne hr.symm
    refine ⟨t, ⟨⟨i, hi, n - 1, by omega, ?_⟩, hk⟩, hr⟩
    simpa only [Nat.sub_add_cancel (by omega : 1 ≤ n)] using ht
  · rintro ⟨t, ⟨⟨i, hi, j, hj, ht⟩, hk⟩, hr⟩
    refine ⟨⟨t, ⟨⟨i, hi, j + 1, by omega, ht⟩, hk⟩, hr⟩, ?_⟩
    subst r
    apply substring_nonempty
    simp only [allSubstrings, List.mem_flatMap, List.mem_map, List.mem_range]
    exact ⟨i, hi, j, hj, ht⟩

-- !benchmark @end proof_aux


theorem shortestBeautifulSubstring_spec_satisfied (s: String) (k: Nat) (h_precond : shortestBeautifulSubstring_precond (s) (k)) :
    shortestBeautifulSubstring_postcond (s) (k) (shortestBeautifulSubstring (s) (k) h_precond) h_precond := by
  -- !benchmark @start proof
  let cs := (allSubstrings s.data).filter (fun t => countOnes t = k)
  let ts := (((List.range s.data.length).flatMap (fun i =>
    (List.range (s.data.length - i + 1)).map (fun n => (s.data.drop i).take n))).filter
    (fun t => countOnes t = k)).map (·.asString) |>.filter (fun t => t ≠ "")
  have hm : ∀ r, r ∈ ts ↔ ∃ t ∈ cs, String.mk t = r :=
    target_membership s.data k
  change (shortestBeautifulSubstring s k h_precond = "" ∧ ts = []) ∨
    (shortestBeautifulSubstring s k h_precond ∈ ts ∧
      ∀ r ∈ ts, r.length > (shortestBeautifulSubstring s k h_precond).length ∨
        (r.length = (shortestBeautifulSubstring s k h_precond).length ∧
          shortestBeautifulSubstring s k h_precond ≤ r))
  have hout : shortestBeautifulSubstring s k h_precond =
      match cs.foldl beautyStep none with
      | some b => String.mk b
      | none => "" := rfl
  rw [hout]
  cases hc : cs with
  | nil =>
    left
    constructor
    · rfl
    · apply List.eq_nil_iff_forall_not_mem.mpr
      intro r hr
      obtain ⟨t, ht, _⟩ := (hm r).mp hr
      simp [hc] at ht
  | cons a xs =>
    obtain ⟨b, hb, hmem, hmin⟩ := beauty_fold xs a
    simp only [List.foldl_cons, beautyStep, hb]
    right
    constructor
    · exact (hm _).mpr ⟨b, by simpa only [hc] using hmem, rfl⟩
    · intro r hr
      obtain ⟨t, ht, rfl⟩ := (hm r).mp hr
      have h := hmin t (by simpa only [hc] using ht)
      rcases h with h | ⟨he, hl⟩
      · exact Or.inl h
      · exact Or.inr ⟨he.symm, hl⟩
  -- !benchmark @end proof


