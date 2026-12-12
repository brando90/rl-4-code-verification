-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux

@[reducible, simp]
def sumOfDigits_precond (n : Nat) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def sumOfDigits (n : Nat) (h_precond : sumOfDigits_precond (n)) : Nat :=
  -- !benchmark @start code
  let rec loop (n : Nat) (acc : Nat) : Nat :=
    if n = 0 then acc
    else loop (n / 10) (acc + n % 10)
  loop n 0
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def sumOfDigits_postcond (n : Nat) (result: Nat) (h_precond : sumOfDigits_precond (n)) :=
  -- !benchmark @start postcond
  result - List.sum (List.map (fun c => Char.toNat c - Char.toNat '0') (String.toList (Nat.repr n))) = 0 ∧
  List.sum (List.map (fun c => Char.toNat c - Char.toNat '0') (String.toList (Nat.repr n))) - result = 0
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
theorem sumOfDigits_digitChar_lt (d : Nat) (h : d < 10) :
    Char.toNat (Nat.digitChar d) - Char.toNat '0' = d := by
  have key : ∀ d, d < 10 → Char.toNat (Nat.digitChar d) - Char.toNat '0' = d := by decide
  exact key d h

theorem sumOfDigits_core (fuel : Nat) : ∀ (n : Nat) (ds : List Char), n < fuel →
    List.sum (List.map (fun c => Char.toNat c - Char.toNat '0') (Nat.toDigitsCore 10 fuel n ds)) =
    sumOfDigits.loop n (List.sum (List.map (fun c => Char.toNat c - Char.toNat '0') ds)) := by
  induction fuel with
  | zero => intro n ds h; exact absurd h (Nat.not_lt_zero _)
  | succ fuel ih =>
    intro n ds h
    have hd := sumOfDigits_digitChar_lt (n % 10) (Nat.mod_lt _ (by decide))
    by_cases h0 : n / 10 = 0
    · have e1 : Nat.toDigitsCore 10 (fuel + 1) n ds = Nat.digitChar (n % 10) :: ds := by
        simp [Nat.toDigitsCore, h0]
      rw [e1, List.map_cons, List.sum_cons, hd]
      by_cases hn : n = 0
      · subst hn
        rw [sumOfDigits.loop]
        simp
      · rw [sumOfDigits.loop, if_neg hn, h0, sumOfDigits.loop, if_pos rfl]
        omega
    · have e1 : Nat.toDigitsCore 10 (fuel + 1) n ds
          = Nat.toDigitsCore 10 fuel (n / 10) (Nat.digitChar (n % 10) :: ds) := by
        simp [Nat.toDigitsCore, h0]
      have hn : n ≠ 0 := by
        intro hn; subst hn; exact h0 rfl
      have hlt : n / 10 < fuel := by omega
      rw [e1, ih _ _ hlt, List.map_cons, List.sum_cons, hd]
      conv => rhs; rw [sumOfDigits.loop, if_neg hn]
      rw [Nat.add_comm]

theorem sumOfDigits_core_append (fuel : Nat) : ∀ (n : Nat) (ds : List Char), n < fuel →
    Nat.toDigitsCore 10 fuel n ds = Nat.toDigitsCore 10 fuel n [] ++ ds := by
  induction fuel with
  | zero => intro n ds h; exact absurd h (Nat.not_lt_zero _)
  | succ fuel ih =>
    intro n ds h
    by_cases h0 : n / 10 = 0
    · simp [Nat.toDigitsCore, h0]
    · have hlt : n / 10 < fuel := by omega
      have e1 : ∀ l, Nat.toDigitsCore 10 (fuel + 1) n l
          = Nat.toDigitsCore 10 fuel (n / 10) (Nat.digitChar (n % 10) :: l) := by
        intro l; simp [Nat.toDigitsCore, h0]
      rw [e1, e1, ih _ _ hlt, ih _ [Nat.digitChar (n % 10)] hlt, List.append_assoc]
      rfl

theorem sumOfDigits_core_fuel (fuel : Nat) : ∀ (fuel' n : Nat) (ds : List Char), n < fuel → n < fuel' →
    Nat.toDigitsCore 10 fuel n ds = Nat.toDigitsCore 10 fuel' n ds := by
  induction fuel with
  | zero => intro fuel' n ds h; exact absurd h (Nat.not_lt_zero _)
  | succ fuel ih =>
    intro fuel' n ds h h'
    cases fuel' with
    | zero => exact absurd h' (Nat.not_lt_zero _)
    | succ k =>
      by_cases h0 : n / 10 = 0
      · simp [Nat.toDigitsCore, h0]
      · have e1 : ∀ m, Nat.toDigitsCore 10 (m + 1) n ds
            = Nat.toDigitsCore 10 m (n / 10) (Nat.digitChar (n % 10) :: ds) := by
          intro m; simp [Nat.toDigitsCore, h0]
        rw [e1, e1]
        exact ih _ _ _ (by omega) (by omega)

@[simp] theorem sumOfDigits_repr_data (n : Nat) : (Nat.repr n).data = Nat.toDigits 10 n := rfl

@[simp] theorem sumOfDigits_repr_toList (n : Nat) : (Nat.repr n).toList = Nat.toDigits 10 n := rfl

@[simp] theorem sumOfDigits_toDigits_lt (n : Nat) (h : n < 10) :
    Nat.toDigits 10 n = [Nat.digitChar n] := by
  have h0 : n / 10 = 0 := by omega
  have h1 : n % 10 = n := Nat.mod_eq_of_lt h
  simp [Nat.toDigits, Nat.toDigitsCore, h0, h1]

@[simp] theorem sumOfDigits_toDigits_ge (n : Nat) (h : 10 ≤ n) :
    Nat.toDigits 10 n = Nat.toDigits 10 (n / 10) ++ [Nat.digitChar (n % 10)] := by
  have h0 : n / 10 ≠ 0 := by omega
  have e1 : Nat.toDigits 10 n = Nat.toDigitsCore 10 n (n / 10) [Nat.digitChar (n % 10)] := by
    simp [Nat.toDigits, Nat.toDigitsCore, h0]
  rw [e1, sumOfDigits_core_append _ _ _ (by omega),
    sumOfDigits_core_fuel n (n / 10 + 1) _ _ (by omega) (by omega)]
  rfl

@[simp] theorem sumOfDigits_digitChar_toNat (d : Nat) (h : d < 10) :
    Char.toNat (Nat.digitChar d) = d + 48 := by
  have key : ∀ d, d < 10 → Char.toNat (Nat.digitChar d) = d + 48 := by decide
  exact key d h

-- !benchmark @end proof_aux


theorem sumOfDigits_spec_satisfied (n: Nat) (h_precond : sumOfDigits_precond (n)) :
    sumOfDigits_postcond (n) (sumOfDigits (n) h_precond) h_precond := by
  -- !benchmark @start proof
  have h1 : String.toList (Nat.repr n) = Nat.toDigitsCore 10 (n + 1) n [] := rfl
  have h2 : sumOfDigits n h_precond = sumOfDigits.loop n 0 := rfl
  have h3 := sumOfDigits_core (n + 1) n [] (Nat.lt_succ_self n)
  simp only [sumOfDigits_postcond]
  rw [h1, h3, h2]
  simp
  -- !benchmark @end proof
