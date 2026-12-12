-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux
def isDigit (c : Char) : Bool :=
  (c ≥ '0') && (c ≤ '9')
-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def allDigits_precond (s : String) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def allDigits (s : String) (h_precond : allDigits_precond (s)) : Bool :=
  -- !benchmark @start code
  let rec loop (it : String.Iterator) : Bool :=
    if it.atEnd then
      true
    else
      if !isDigit it.curr then
        false
      else
        loop it.next
  loop s.iter
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def allDigits_postcond (s : String) (result: Bool) (h_precond : allDigits_precond (s)) :=
  -- !benchmark @start postcond
  (result = true ↔ ∀ c ∈ s.toList, isDigit c)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
def ad61Len : List Char → Nat
  | [] => 0
  | c :: cs => c.utf8Size + ad61Len cs

theorem ad61Len_append (l1 l2 : List Char) : ad61Len (l1 ++ l2) = ad61Len l1 + ad61Len l2 := by
  induction l1 with
  | nil => simp [ad61Len]
  | cons c l ih => simp only [List.cons_append, ad61Len, ih]; omega

theorem endPos_L (l : List Char) : (String.endPos ⟨l⟩).byteIdx = ad61Len l := by
  induction l with
  | nil => rfl
  | cons c l ih =>
    show String.utf8ByteSize ⟨c :: l⟩ = _
    show String.utf8ByteSize ⟨l⟩ + c.utf8Size = _
    have : String.utf8ByteSize ⟨l⟩ = ad61Len l := ih
    simp only [ad61Len]; omega

theorem getAux_L (l1 l2 : List Char) (c : Char) (i : String.Pos) :
    String.utf8GetAux (l1 ++ c :: l2) i ⟨i.byteIdx + ad61Len l1⟩ = c := by
  induction l1 generalizing i with
  | nil => simp [String.utf8GetAux, ad61Len]
  | cons d l ih =>
    simp only [List.cons_append, String.utf8GetAux]
    have hpos := Char.utf8Size_pos d
    have hne : i ≠ ⟨i.byteIdx + ad61Len (d :: l)⟩ := by
      intro h
      have := congrArg String.Pos.byteIdx h
      simp only [ad61Len] at this; omega
    rw [if_neg hne]
    have := ih (i + d)
    have heq : (⟨i.byteIdx + ad61Len (d :: l)⟩ : String.Pos) = ⟨(i + d).byteIdx + ad61Len l⟩ := by
      simp only [ad61Len, String.pos_add_char]; congr 1; omega
    rw [heq]; exact this

theorem loop_spec (l2 l1 : List Char) :
    allDigits.loop ⟨⟨l1 ++ l2⟩, ⟨ad61Len l1⟩⟩ = true ↔ ∀ c ∈ l2, isDigit c := by
  induction l2 generalizing l1 with
  | nil =>
    rw [allDigits.loop]
    have : (String.Iterator.atEnd ⟨⟨l1 ++ []⟩, ⟨ad61Len l1⟩⟩) = true := by
      simp only [String.Iterator.atEnd, decide_eq_true_eq, endPos_L, List.append_nil]
      exact Nat.le_refl _
    rw [if_pos this]; simp
  | cons c l ih =>
    rw [allDigits.loop]
    have hat : (String.Iterator.atEnd ⟨⟨l1 ++ c :: l⟩, ⟨ad61Len l1⟩⟩) = false := by
      simp only [String.Iterator.atEnd, decide_eq_false_iff_not, endPos_L, ad61Len_append, ad61Len]
      have := Char.utf8Size_pos c
      omega
    have hcurr : String.Iterator.curr ⟨⟨l1 ++ c :: l⟩, ⟨ad61Len l1⟩⟩ = c := by
      have := getAux_L l1 l c 0
      simp only [String.Pos.byteIdx_zero, Nat.zero_add] at this
      exact this
    have hnext : String.Iterator.next ⟨⟨l1 ++ c :: l⟩, ⟨ad61Len l1⟩⟩ = ⟨⟨(l1 ++ [c]) ++ l⟩, ⟨ad61Len (l1 ++ [c])⟩⟩ := by
      show String.Iterator.mk (String.mk (l1 ++ c :: l)) (String.Pos.mk (ad61Len l1) + String.get (String.mk (l1 ++ c :: l)) (String.Pos.mk (ad61Len l1))) = _
      have h2 : String.get ⟨l1 ++ c :: l⟩ ⟨ad61Len l1⟩ = c := hcurr
      rw [h2]
      simp only [List.append_assoc, List.singleton_append, ad61Len_append, ad61Len]
      congr 1
    rw [hat, hcurr, hnext]
    have ih' := ih (l1 ++ [c])
    cases h : isDigit c
    · simp [h]
    · simp only [Bool.false_eq_true, if_false, Bool.not_true, ih', List.mem_cons]
      constructor
      · intro H x hx; rcases hx with rfl | hx; exact h; exact H x hx
      · intro H x hx; exact H x (Or.inr hx)

attribute [simp] isDigit
-- !benchmark @end proof_aux


theorem allDigits_spec_satisfied (s: String) (h_precond : allDigits_precond (s)) :
    allDigits_postcond (s) (allDigits (s) h_precond) h_precond := by
  -- !benchmark @start proof
  have h := loop_spec s.data []
  simpa [allDigits, String.iter, ad61Len] using h
  -- !benchmark @end proof
