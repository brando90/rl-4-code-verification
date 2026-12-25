/-!
# Formal Lean 4 Proofs: GRPO Partial-Credit Hijacking & Utility-Law Starvation

Machine-checked proofs in pure Lean 4 Core (zero `sorry`, zero external dependencies,
standard axioms only) supporting the ICML 2027 submission (Experiments 29A & 36).

All 10 theorems (1A–5B) are proved generically over ANY partially ordered field `F`
(hence holding over both `ℝ` and `ℚ` simultaneously):

1. `grpo_adv_l2_sq_eq_G` & `grpo_hijacking_scale_invariance` (1A–1B):
   For any group size `G > 0` and ANY non-constant reward vector `r` scaled by ANY `ε ≠ 0`,
   the variance-normalized squared L2 norm of standard GRPO advantages is identically `G`,
   matching any mixed binary proof group `b ∈ {0, 1}^G` exactly regardless of how small `ε` is.
2. `drgrpo_bounded_nuisance_l2_sq` (2, Popoviciu's inequality):
   Under unnormalized (Dr.GRPO / RLOO) group-centered advantages `A_i = r_i - μ`, any all-fail
   nuisance vector bounded in `[0, ε]` satisfies `∑_i (r_i - μ)^2 ≤ G · ε^2 / 4`, attenuating
   nuisance advantage energy strictly as `O(ε^2)`.
3. `strict_gated_all_fail_zero` & `strict_gated_mixed_preserves_smooth` (3A–3B):
   Over the explicit boolean indicator `strictGateIndicator s` (`𝟙[∃ i, s i = true]`),
   every all-fail group (`∀ i, s i = false`) yields identically zero advantage and zero L2 energy,
   while every strict-passing group (`∃ i, s i = true`) preserves `r_smooth` identically.
4. `linear_neg_slope_unbounded_starvation`, `michaelis_menten_bounds`, &
   `michaelis_menten_starvation_limit` (4A–4C):
   Any negative-slope linear-in-`log ρ` law `c₀ - b·t` (`b > 0`) diverges above every bound `M`
   in the starvation limit (`t = log ρ → -∞`), whereas the Michaelis-Menten saturating factor
   `ρ / (ρ + ρ₀)` (`ρ ≥ 0, ρ₀ > 0`) stays strictly in `[0, 1)` and vanishes below any `δ > 0`
   as `ρ → 0⁺`.
5. `eps_grpo_l2_sq_eq` & `eps_grpo_hijacking_lower_bound` (5A–5B):
   Additive `ε`-stabilized GRPO yields exact squared L2 energy `G · (σ / (σ + ε))^2`,
   retaining at least `G / (1 + c)^2` whenever `0 ≤ ε ≤ c · σ`.
-/

namespace RL4CV.Theory

/-- Standard axioms of an ordered field (satisfied by `ℝ` and `ℚ`). -/
class OrderedField (F : Type) where
  zero : F
  one : F
  add : F → F → F
  neg : F → F
  mul : F → F → F
  inv : F → F
  le : F → F → Prop
  lt : F → F → Prop
  zero_ne_one : zero ≠ one
  add_assoc : ∀ a b c : F, add (add a b) c = add a (add b c)
  add_comm : ∀ a b : F, add a b = add b a
  zero_add : ∀ a : F, add zero a = a
  add_neg : ∀ a : F, add a (neg a) = zero
  mul_assoc : ∀ a b c : F, mul (mul a b) c = mul a (mul b c)
  mul_comm : ∀ a b : F, mul a b = mul b a
  one_mul : ∀ a : F, mul one a = a
  left_distrib : ∀ a b c : F, mul a (add b c) = add (mul a b) (mul a c)
  mul_inv : ∀ a : F, a ≠ zero → mul a (inv a) = one
  inv_zero : inv zero = zero
  le_refl : ∀ a : F, le a a
  le_trans : ∀ {a b c : F}, le a b → le b c → le a c
  le_antisymm : ∀ {a b : F}, le a b → le b a → a = b
  lt_iff : ∀ a b : F, lt a b ↔ le a b ∧ a ≠ b
  add_le_add_left : ∀ {a b : F}, le a b → ∀ c : F, le (add c a) (add c b)
  mul_nonneg : ∀ {a b : F}, le zero a → le zero b → le zero (mul a b)
  sq_nonneg : ∀ a : F, le zero (mul a a)
  zero_lt_one : lt zero one

section Algebra
variable {F : Type} [OF : OrderedField F]

local notation "𝟎" => OrderedField.zero (F := F)
local notation "𝟏" => OrderedField.one (F := F)
local infixl:65 " ⊞ " => OrderedField.add
local prefix:75 "⊝" => OrderedField.neg
local infixl:70 " ⊠ " => OrderedField.mul
local postfix:max "⁻¹" => OrderedField.inv
local infix:50 " ≼ " => OrderedField.le
local infix:50 " ≺ " => OrderedField.lt

def fsub (a b : F) : F := a ⊞ (⊝b)
def fdiv (a b : F) : F := a ⊠ b⁻¹
def ofNat : Nat → F
  | 0 => 𝟎
  | n + 1 => ofNat n ⊞ 𝟏

local infixl:65 " ⊟ " => fsub
local infixl:70 " ⊘ " => fdiv

theorem add_zero (a : F) : a ⊞ 𝟎 = a := by
  rw [OF.add_comm, OF.zero_add]

theorem neg_add (a : F) : (⊝a) ⊞ a = 𝟎 := by
  rw [OF.add_comm, OF.add_neg]

theorem mul_one (a : F) : a ⊠ 𝟏 = a := by
  rw [OF.mul_comm, OF.one_mul]

theorem right_distrib (a b c : F) : (a ⊞ b) ⊠ c = (a ⊠ c) ⊞ (b ⊠ c) := by
  rw [OF.mul_comm, OF.left_distrib, OF.mul_comm c a, OF.mul_comm c b]

theorem add_right_cancel {a b c : F} (h : a ⊞ c = b ⊞ c) : a = b := by
  have h1 : (a ⊞ c) ⊞ (⊝c) = (b ⊞ c) ⊞ (⊝c) := congrArg (fun x => x ⊞ (⊝c)) h
  rw [OF.add_assoc, OF.add_assoc, OF.add_neg, add_zero, add_zero] at h1
  exact h1

theorem mul_zero (a : F) : a ⊠ 𝟎 = 𝟎 := by
  have h : (a ⊠ 𝟎) ⊞ (a ⊠ 𝟎) = 𝟎 ⊞ (a ⊠ 𝟎) := by
    rw [← OF.left_distrib, OF.zero_add, OF.zero_add]
  exact add_right_cancel h

theorem zero_mul (a : F) : 𝟎 ⊠ a = 𝟎 := by
  rw [OF.mul_comm, mul_zero]

theorem neg_unique {a b : F} (h : a ⊞ b = 𝟎) : b = ⊝a := by
  have h1 : (⊝a) ⊞ (a ⊞ b) = (⊝a) ⊞ 𝟎 := congrArg (fun x => (⊝a) ⊞ x) h
  rw [← OF.add_assoc, neg_add, OF.zero_add, add_zero] at h1
  exact h1

theorem neg_neg (a : F) : ⊝(⊝a) = a := (neg_unique (neg_add a)).symm

theorem neg_add_distrib (a b : F) : ⊝(a ⊞ b) = (⊝a) ⊞ (⊝b) := by
  symm; apply neg_unique
  rw [OF.add_assoc, ← OF.add_assoc b (⊝a), OF.add_comm b (⊝a),
      OF.add_assoc (⊝a) b (⊝b), OF.add_neg, add_zero, OF.add_neg]

theorem mul_neg (a b : F) : a ⊠ (⊝b) = ⊝(a ⊠ b) := by
  apply neg_unique
  rw [← OF.left_distrib, OF.add_neg, mul_zero]

theorem neg_mul (a b : F) : (⊝a) ⊠ b = ⊝(a ⊠ b) := by
  rw [OF.mul_comm, mul_neg, OF.mul_comm]

theorem neg_mul_neg (a b : F) : (⊝a) ⊠ (⊝b) = a ⊠ b := by
  rw [neg_mul, mul_neg, neg_neg]

theorem fsub_self (a : F) : (a ⊟ a) = 𝟎 := OF.add_neg a

theorem mul_fsub (c a b : F) : c ⊠ (a ⊟ b) = (c ⊠ a) ⊟ (c ⊠ b) := by
  unfold fsub; rw [OF.left_distrib, mul_neg]

theorem inv_mul_cancel {a : F} (ha : a ≠ 𝟎) : a⁻¹ ⊠ a = 𝟏 := by
  rw [OF.mul_comm, OF.mul_inv a ha]

theorem mul_ne_zero {a b : F} (ha : a ≠ 𝟎) (hb : b ≠ 𝟎) : a ⊠ b ≠ 𝟎 := by
  intro h
  have h1 : (a ⊠ b) ⊠ b⁻¹ = 𝟎 ⊠ b⁻¹ := congrArg (fun x => x ⊠ b⁻¹) h
  rw [OF.mul_assoc, OF.mul_inv b hb, mul_one, zero_mul] at h1
  exact ha h1

theorem inv_ne_zero {a : F} (ha : a ≠ 𝟎) : a⁻¹ ≠ 𝟎 := by
  intro h
  have h1 := OF.mul_inv a ha
  rw [h, mul_zero] at h1
  exact OF.zero_ne_one h1

theorem inv_unique {a b : F} (ha : a ≠ 𝟎) (h : a ⊠ b = 𝟏) : b = a⁻¹ := by
  have h1 : a⁻¹ ⊠ (a ⊠ b) = a⁻¹ ⊠ 𝟏 := congrArg (fun x => a⁻¹ ⊠ x) h
  rw [← OF.mul_assoc, inv_mul_cancel ha, OF.one_mul, mul_one] at h1
  exact h1

theorem inv_inv {a : F} (ha : a ≠ 𝟎) : (a⁻¹)⁻¹ = a := by
  symm; exact inv_unique (inv_ne_zero ha) (inv_mul_cancel ha)

theorem inv_mul_distrib {a b : F} (ha : a ≠ 𝟎) (hb : b ≠ 𝟎) :
    (a ⊠ b)⁻¹ = b⁻¹ ⊠ a⁻¹ := by
  symm; apply inv_unique (mul_ne_zero ha hb)
  rw [OF.mul_assoc, ← OF.mul_assoc b b⁻¹, OF.mul_inv b hb, OF.one_mul, OF.mul_inv a ha]

theorem add_fdiv (a b d : F) : (a ⊞ b) ⊘ d = (a ⊘ d) ⊞ (b ⊘ d) := by
  unfold fdiv; exact right_distrib a b d⁻¹

theorem mul_fdiv_assoc (c a d : F) : (c ⊠ a) ⊘ d = c ⊠ (a ⊘ d) := by
  unfold fdiv; exact OF.mul_assoc c a d⁻¹

theorem fdiv_self {a : F} (ha : a ≠ 𝟎) : a ⊘ a = 𝟏 := OF.mul_inv a ha

theorem zero_fdiv (a : F) : 𝟎 ⊘ a = 𝟎 := zero_mul a⁻¹

theorem mul_fdiv_cancel_left {a : F} (b : F) (ha : a ≠ 𝟎) : a ⊠ (b ⊘ a) = b := by
  unfold fdiv; rw [OF.mul_comm b a⁻¹, ← OF.mul_assoc, OF.mul_inv a ha, OF.one_mul]

theorem mul_fdiv_cancel_right (a : F) {b : F} (hb : b ≠ 𝟎) : (a ⊠ b) ⊘ b = a := by
  unfold fdiv; rw [OF.mul_assoc, OF.mul_inv b hb, mul_one]

theorem add_le_add_right {a b : F} (h : a ≼ b) (c : F) : (a ⊞ c) ≼ (b ⊞ c) := by
  rw [OF.add_comm a c, OF.add_comm b c]; exact OF.add_le_add_left h c

theorem add_le_add {a b c d : F} (h1 : a ≼ b) (h2 : c ≼ d) : (a ⊞ c) ≼ (b ⊞ d) :=
  OF.le_trans (add_le_add_right h1 c) (OF.add_le_add_left h2 b)

theorem fsub_nonneg_of_le {a b : F} (h : a ≼ b) : 𝟎 ≼ (b ⊟ a) := by
  have h1 := add_le_add_right h (⊝a)
  rw [OF.add_neg] at h1
  exact h1

theorem le_of_fsub_nonneg {a b : F} (h : 𝟎 ≼ (b ⊟ a)) : a ≼ b := by
  have h1 := add_le_add_right h a
  unfold fsub at h1
  rw [OF.zero_add, OF.add_assoc, neg_add, add_zero] at h1
  exact h1

theorem mul_le_mul_of_nonneg_right {a b c : F} (h : a ≼ b) (hc : 𝟎 ≼ c) :
    (a ⊠ c) ≼ (b ⊠ c) := by
  have hsub : 𝟎 ≼ (b ⊟ a) := fsub_nonneg_of_le h
  have hmul : 𝟎 ≼ ((b ⊟ a) ⊠ c) := OF.mul_nonneg hsub hc
  have heq : (b ⊟ a) ⊠ c = (b ⊠ c) ⊟ (a ⊠ c) := by
    rw [OF.mul_comm, mul_fsub, OF.mul_comm c b, OF.mul_comm c a]
  rw [heq] at hmul
  exact le_of_fsub_nonneg hmul

theorem le_of_lt {a b : F} (h : a ≺ b) : a ≼ b := ((OF.lt_iff a b).mp h).1

theorem ne_of_lt {a b : F} (h : a ≺ b) : a ≠ b := ((OF.lt_iff a b).mp h).2

theorem add_pos_of_nonneg_of_pos {a b : F} (ha : 𝟎 ≼ a) (hb : 𝟎 ≺ b) : 𝟎 ≺ (a ⊞ b) := by
  have hle : b ≼ (a ⊞ b) := by
    have := add_le_add_right ha b; rwa [OF.zero_add] at this
  rw [OF.lt_iff] at hb ⊢
  refine ⟨OF.le_trans hb.1 hle, ?_⟩
  intro heq
  have hb0 : b = 𝟎 := by
    have h1 : b ≼ 𝟎 := by rw [heq]; exact hle
    exact OF.le_antisymm h1 hb.1
  exact hb.2 hb0.symm

theorem lt_add_of_pos_right (a : F) {b : F} (hb : 𝟎 ≺ b) : a ≺ (a ⊞ b) := by
  rw [OF.lt_iff] at hb ⊢
  constructor
  · have := OF.add_le_add_left hb.1 a; rwa [add_zero] at this
  · intro heq
    have h1 : a ⊞ 𝟎 = a ⊞ b := by rw [add_zero]; exact heq
    have h2 : 𝟎 ⊞ a = b ⊞ a := by rw [OF.add_comm 𝟎 a, OF.add_comm b a]; exact h1
    exact hb.2 (add_right_cancel h2)

theorem mul_pos {a b : F} (ha : 𝟎 ≺ a) (hb : 𝟎 ≺ b) : 𝟎 ≺ (a ⊠ b) := by
  rw [OF.lt_iff] at ha hb ⊢
  refine ⟨OF.mul_nonneg ha.1 hb.1, ?_⟩
  intro heq
  exact mul_ne_zero ha.2.symm hb.2.symm heq.symm

theorem inv_pos {a : F} (ha : 𝟎 ≺ a) : 𝟎 ≺ a⁻¹ := by
  have hne : a ≠ 𝟎 := (ne_of_lt ha).symm
  have hinv_ne : a⁻¹ ≠ 𝟎 := inv_ne_zero hne
  have hsq : 𝟎 ≼ (a⁻¹ ⊠ a⁻¹) := OF.sq_nonneg a⁻¹
  have h1 : 𝟎 ≼ (a ⊠ (a⁻¹ ⊠ a⁻¹)) := OF.mul_nonneg (le_of_lt ha) hsq
  rw [← OF.mul_assoc, OF.mul_inv a hne, OF.one_mul] at h1
  exact (OF.lt_iff 𝟎 a⁻¹).mpr ⟨h1, hinv_ne.symm⟩

theorem fdiv_nonneg {a b : F} (ha : 𝟎 ≼ a) (hb : 𝟎 ≺ b) : 𝟎 ≼ (a ⊘ b) :=
  OF.mul_nonneg ha (le_of_lt (inv_pos hb))

theorem fdiv_le_fdiv_of_pos_right {a b c : F} (h : a ≼ b) (hc : 𝟎 ≺ c) :
    (a ⊘ c) ≼ (b ⊘ c) :=
  mul_le_mul_of_nonneg_right h (le_of_lt (inv_pos hc))

theorem fdiv_lt_fdiv_of_pos_right {a b c : F} (h : a ≺ b) (hc : 𝟎 ≺ c) :
    (a ⊘ c) ≺ (b ⊘ c) := by
  have hle := fdiv_le_fdiv_of_pos_right (le_of_lt h) hc
  rw [OF.lt_iff]
  refine ⟨hle, ?_⟩
  intro heq
  have hcne : c ≠ 𝟎 := (ne_of_lt hc).symm
  have h1 : (a ⊘ c) ⊠ c = (b ⊘ c) ⊠ c := congrArg (fun x => x ⊠ c) heq
  unfold fdiv at h1
  rw [OF.mul_assoc, inv_mul_cancel hcne, mul_one, OF.mul_assoc, inv_mul_cancel hcne, mul_one] at h1
  exact ne_of_lt h h1

theorem ofNat_nonneg (n : Nat) : 𝟎 ≼ (ofNat n : F) := by
  induction n with
  | zero => exact OF.le_refl 𝟎
  | succ k ih =>
    unfold ofNat
    have h1 := add_le_add ih (le_of_lt OF.zero_lt_one)
    rwa [OF.zero_add] at h1

theorem two_pos : 𝟎 ≺ (ofNat 2 : F) := by
  show 𝟎 ≺ ((𝟎 ⊞ 𝟏) ⊞ 𝟏)
  rw [OF.zero_add]
  exact add_pos_of_nonneg_of_pos (le_of_lt OF.zero_lt_one) OF.zero_lt_one

theorem two_ne_zero : (ofNat 2 : F) ≠ 𝟎 := (ne_of_lt two_pos).symm

theorem four_eq_two_mul_two : (ofNat 4 : F) = ofNat 2 ⊠ ofNat 2 := by
  have h2 : (ofNat 2 : F) = 𝟏 ⊞ 𝟏 := by simp [ofNat, OF.zero_add]
  have h4 : (ofNat 4 : F) = ((𝟏 ⊞ 𝟏) ⊞ 𝟏) ⊞ 𝟏 := by simp [ofNat, OF.zero_add]
  rw [h4, h2, OF.left_distrib, right_distrib, OF.one_mul, OF.add_assoc]

theorem four_ne_zero : (ofNat 4 : F) ≠ 𝟎 := by
  rw [four_eq_two_mul_two]; exact mul_ne_zero two_ne_zero two_ne_zero

/-- Finite sum over `Fin n`. -/
def sumFin : (n : Nat) → (Fin n → F) → F
  | 0, _ => 𝟎
  | n + 1, f => sumFin n (fun i => f i.castSucc) ⊞ f ⟨n, Nat.lt_succ_self n⟩

theorem sumFin_const (n : Nat) (c : F) : sumFin n (fun _ => c) = ofNat n ⊠ c := by
  induction n with
  | zero => simp [sumFin, ofNat, zero_mul]
  | succ k ih =>
    simp only [sumFin, ih, ofNat]
    rw [right_distrib, OF.one_mul]

theorem sumFin_add (n : Nat) (f g : Fin n → F) :
    sumFin n (fun i => f i ⊞ g i) = sumFin n f ⊞ sumFin n g := by
  induction n with
  | zero => simp [sumFin, OF.zero_add]
  | succ k ih =>
    simp only [sumFin, ih]
    rw [OF.add_assoc, OF.add_assoc]
    congr 1
    rw [← OF.add_assoc, OF.add_comm (sumFin k _) (f _), OF.add_assoc]

theorem sumFin_mul_left (n : Nat) (c : F) (f : Fin n → F) :
    sumFin n (fun i => c ⊠ f i) = c ⊠ sumFin n f := by
  induction n with
  | zero => simp [sumFin, mul_zero]
  | succ k ih =>
    simp only [sumFin, ih, OF.left_distrib]

theorem sumFin_fdiv_right (n : Nat) (f : Fin n → F) (d : F) :
    sumFin n (fun i => f i ⊘ d) = sumFin n f ⊘ d := by
  induction n with
  | zero => simp [sumFin, zero_fdiv]
  | succ k ih =>
    simp only [sumFin, ih, add_fdiv]

theorem sumFin_le_sumFin (n : Nat) (f g : Fin n → F) (h : ∀ i : Fin n, f i ≼ g i) :
    sumFin n f ≼ sumFin n g := by
  induction n with
  | zero => exact OF.le_refl 𝟎
  | succ k ih =>
    simp only [sumFin]
    exact add_le_add (ih _ _ (fun i => h i.castSucc)) (h ⟨k, Nat.lt_succ_self k⟩)

/-- Group mean, Dr.GRPO centered advantage, sum of squared deviations, population variance,
    and squared L2 norm of standard GRPO variance-normalized advantages. -/
def groupMean {G : Nat} (r : Fin G → F) : F := sumFin G r ⊘ ofNat G
def drgrpoAdv {G : Nat} (r : Fin G → F) (i : Fin G) : F := r i ⊟ groupMean r
def ssCentered {G : Nat} (r : Fin G → F) : F := sumFin G (fun i => drgrpoAdv r i ⊠ drgrpoAdv r i)
def groupVar {G : Nat} (r : Fin G → F) : F := ssCentered r ⊘ ofNat G
def grpoAdvL2Sq {G : Nat} (r : Fin G → F) : F :=
  sumFin G (fun i => (drgrpoAdv r i ⊠ drgrpoAdv r i) ⊘ groupVar r)

/-- **Theorem 1A (Exact GRPO Norm Collapse):**
    For any group size `G` with `(G : F) ≠ 0` and ANY non-constant reward vector `r`
    (`groupVar r ≠ 0`), the squared L2 norm of standard GRPO advantages is identically `G`. -/
theorem grpo_adv_l2_sq_eq_G {G : Nat} (hG : (ofNat G : F) ≠ 𝟎)
    (r : Fin G → F) (hvar : groupVar r ≠ 𝟎) :
    grpoAdvL2Sq r = ofNat G := by
  unfold grpoAdvL2Sq groupVar at *
  rw [sumFin_fdiv_right]
  have hss : ssCentered r ≠ 𝟎 := by
    intro h0; apply hvar; rw [h0, zero_fdiv]
  change ssCentered r ⊘ (ssCentered r ⊘ ofNat G) = ofNat G
  unfold fdiv
  rw [inv_mul_distrib hss (inv_ne_zero hG), inv_inv hG]
  rw [OF.mul_comm (ofNat G) (ssCentered r)⁻¹, ← OF.mul_assoc, OF.mul_inv _ hss, OF.one_mul]

/-- **Theorem 1B (GRPO Partial-Credit Hijacking Scale-Invariance):**
    Scaling an all-fail nuisance vector `r_fail` by ANY tiny `ε ≠ 0` leaves its standard GRPO
    squared L2 advantage norm IDENTICAL to any mixed binary proof group `r_bin` (`= G`). -/
theorem grpo_hijacking_scale_invariance {G : Nat} (hG : (ofNat G : F) ≠ 𝟎)
    (r_fail r_bin : Fin G → F) (eps : F) (heps : eps ≠ 𝟎)
    (hfail : groupVar r_fail ≠ 𝟎) (hbin : groupVar r_bin ≠ 𝟎) :
    grpoAdvL2Sq (fun i => eps ⊠ r_fail i) = grpoAdvL2Sq r_bin := by
  have hmean : groupMean (fun i => eps ⊠ r_fail i) = eps ⊠ groupMean r_fail := by
    unfold groupMean; rw [sumFin_mul_left, mul_fdiv_assoc]
  have hss : ssCentered (fun i => eps ⊠ r_fail i) = (eps ⊠ eps) ⊠ ssCentered r_fail := by
    unfold ssCentered
    have hfun : (fun i => drgrpoAdv (fun j => eps ⊠ r_fail j) i ⊠ drgrpoAdv (fun j => eps ⊠ r_fail j) i) =
                (fun i => (eps ⊠ eps) ⊠ (drgrpoAdv r_fail i ⊠ drgrpoAdv r_fail i)) := by
      funext i
      unfold drgrpoAdv
      rw [hmean, ← mul_fsub]
      rw [OF.mul_assoc, ← OF.mul_assoc (r_fail i ⊟ groupMean r_fail) eps,
          OF.mul_comm (r_fail i ⊟ groupMean r_fail) eps,
          OF.mul_assoc, ← OF.mul_assoc]
    rw [hfun, sumFin_mul_left]
  have hvar_scaled : groupVar (fun i => eps ⊠ r_fail i) ≠ 𝟎 := by
    unfold groupVar at *
    rw [hss, mul_fdiv_assoc]
    exact mul_ne_zero (mul_ne_zero heps heps) hfail
  rw [grpo_adv_l2_sq_eq_G hG _ hvar_scaled, grpo_adv_l2_sq_eq_G hG _ hbin]

theorem sumFin_drgrpoAdv_zero {G : Nat} (hG : (ofNat G : F) ≠ 𝟎) (r : Fin G → F) :
    sumFin G (drgrpoAdv r) = 𝟎 := by
  have h1 : drgrpoAdv r = (fun i => r i ⊞ (⊝groupMean r)) := by
    funext i; rfl
  rw [h1, sumFin_add, sumFin_const]
  unfold groupMean
  rw [mul_neg, mul_fdiv_cancel_left _ hG, OF.add_neg]

theorem ssCentered_le_sum_sq_shift {G : Nat} (hG : (ofNat G : F) ≠ 𝟎)
    (r : Fin G → F) (c : F) :
    ssCentered r ≼ sumFin G (fun i => (r i ⊟ c) ⊠ (r i ⊟ c)) := by
  let d : F := groupMean r ⊟ c
  have hdecomp : ∀ i : Fin G,
      (r i ⊟ c) ⊠ (r i ⊟ c) =
      ((drgrpoAdv r i ⊠ drgrpoAdv r i) ⊞ ((ofNat 2 ⊠ d) ⊠ drgrpoAdv r i)) ⊞ (d ⊠ d) := by
    intro i
    have hrc : (r i ⊟ c) = drgrpoAdv r i ⊞ d := by
      unfold drgrpoAdv fsub
      dsimp only [d]
      unfold fsub
      rw [OF.add_assoc, ← OF.add_assoc (⊝groupMean r) (groupMean r) (⊝c),
          neg_add, OF.zero_add]
    rw [hrc, right_distrib, OF.left_distrib, OF.left_distrib]
    have h2 : (ofNat 2 ⊠ d) ⊠ drgrpoAdv r i = (drgrpoAdv r i ⊠ d) ⊞ (d ⊠ drgrpoAdv r i) := by
      have htwo : (ofNat 2 : F) = 𝟏 ⊞ 𝟏 := by simp [ofNat, OF.zero_add]
      rw [htwo, right_distrib, OF.one_mul, right_distrib, OF.mul_comm (drgrpoAdv r i) d]
    rw [h2, ← OF.add_assoc (drgrpoAdv r i ⊠ drgrpoAdv r i),
        ← OF.add_assoc (drgrpoAdv r i ⊠ drgrpoAdv r i ⊞ drgrpoAdv r i ⊠ d) (d ⊠ drgrpoAdv r i) (d ⊠ d)]
  have hsum : sumFin G (fun i => (r i ⊟ c) ⊠ (r i ⊟ c)) =
      ssCentered r ⊞ (ofNat G ⊠ (d ⊠ d)) := by
    have hfn : (fun i => (r i ⊟ c) ⊠ (r i ⊟ c)) =
        (fun i => ((drgrpoAdv r i ⊠ drgrpoAdv r i) ⊞ ((ofNat 2 ⊠ d) ⊠ drgrpoAdv r i)) ⊞ (d ⊠ d)) := by
      funext i; exact hdecomp i
    rw [hfn, sumFin_add, sumFin_add, sumFin_mul_left, sumFin_drgrpoAdv_zero hG r,
        mul_zero, add_zero, sumFin_const]
    rfl
  rw [hsum]
  have hprod : 𝟎 ≼ (ofNat G ⊠ (d ⊠ d)) := OF.mul_nonneg (ofNat_nonneg G) (OF.sq_nonneg d)
  have hle := OF.add_le_add_left hprod (ssCentered r)
  rwa [add_zero] at hle

theorem sq_dist_midpoint_le {x eps : F} (hx0 : 𝟎 ≼ x) (hxe : x ≼ eps) :
    (x ⊟ (eps ⊘ ofNat 2)) ⊠ (x ⊟ (eps ⊘ ofNat 2)) ≼ (eps ⊠ eps) ⊘ ofNat 4 := by
  let h : F := eps ⊘ ofNat 2
  have hh : h ⊞ h = eps := by
    dsimp only [h]
    rw [← add_fdiv]
    have h2 : eps ⊞ eps = eps ⊠ ofNat 2 := by
      have : (ofNat 2 : F) = 𝟏 ⊞ 𝟏 := by simp [ofNat, OF.zero_add]
      rw [this, OF.left_distrib, mul_one]
    rw [h2, mul_fdiv_cancel_right eps two_ne_zero]
  have hsq : h ⊠ h = (eps ⊠ eps) ⊘ ofNat 4 := by
    dsimp only [h]; unfold fdiv
    rw [OF.mul_assoc, ← OF.mul_assoc (ofNat 2)⁻¹ eps, OF.mul_comm (ofNat 2)⁻¹ eps,
        OF.mul_assoc, ← OF.mul_assoc eps eps, ← inv_mul_distrib two_ne_zero two_ne_zero,
        ← four_eq_two_mul_two]
  have hdiff : ((eps ⊠ eps) ⊘ ofNat 4) ⊟ ((x ⊟ h) ⊠ (x ⊟ h)) = x ⊠ (eps ⊟ x) := by
    rw [← hsq]
    have hexp : (x ⊟ h) ⊠ (x ⊟ h) = ((x ⊠ x) ⊞ (⊝(x ⊠ eps))) ⊞ (h ⊠ h) := by
      unfold fsub
      rw [right_distrib, OF.left_distrib, OF.left_distrib, mul_neg, neg_mul, neg_mul_neg]
      have hmid : (⊝(x ⊠ h)) ⊞ (⊝(h ⊠ x)) = ⊝(x ⊠ eps) := by
        rw [OF.mul_comm h x, ← neg_add_distrib, ← OF.left_distrib, hh]
      rw [OF.add_assoc (x ⊠ x), ← OF.add_assoc (⊝(x ⊠ h)) (⊝(h ⊠ x)), hmid, ← OF.add_assoc]
    rw [hexp]
    unfold fsub
    rw [neg_add_distrib, neg_add_distrib, neg_neg]
    rw [OF.add_comm (h ⊠ h), OF.add_assoc _ (⊝(h ⊠ h)) (h ⊠ h), neg_add, add_zero]
    rw [OF.add_comm (⊝(x ⊠ x)) (x ⊠ eps), OF.left_distrib, mul_neg]
  have hnonneg : 𝟎 ≼ x ⊠ (eps ⊟ x) := OF.mul_nonneg hx0 (fsub_nonneg_of_le hxe)
  rw [← hdiff] at hnonneg
  exact le_of_fsub_nonneg hnonneg

/-- **Theorem 2 (Dr.GRPO Scale-Proportional Attenuation — Popoviciu Bound):**
    Under unnormalized (Dr.GRPO / RLOO) group-centered advantages `drgrpoAdv`, any all-fail
    group bounded in `[0, ε]` satisfies `∑_i (r_i - μ)^2 ≤ G · (ε^2 / 4)`.
    Contrast with Theorem 1: Std-GRPO holds squared L2 norm at `G` regardless of `ε`, whereas
    Dr.GRPO shrinks absolute all-fail squared norm by at least `4 / ε^2` (`1,600×` at `ε = 0.05`)
    and relative nuisance-to-signal energy ratio by `4 σ_mix^2 / ε^2` (`≤ 400×` for binary `{0,1}`
    rewards where `σ_mix^2 ≤ 1/4`). -/
theorem drgrpo_bounded_nuisance_l2_sq {G : Nat} (hG : (ofNat G : F) ≠ 𝟎)
    (r : Fin G → F) (eps : F)
    (hlo : ∀ i : Fin G, 𝟎 ≼ r i) (hhi : ∀ i : Fin G, r i ≼ eps) :
    ssCentered r ≼ ofNat G ⊠ ((eps ⊠ eps) ⊘ ofNat 4) := by
  have h1 := ssCentered_le_sum_sq_shift hG r (eps ⊘ ofNat 2)
  have h2 : sumFin G (fun i => (r i ⊟ (eps ⊘ ofNat 2)) ⊠ (r i ⊟ (eps ⊘ ofNat 2))) ≼
            sumFin G (fun _ => (eps ⊠ eps) ⊘ ofNat 4) :=
    sumFin_le_sumFin G _ _ (fun i => sq_dist_midpoint_le (hlo i) (hhi i))
  rw [sumFin_const] at h2
  exact OF.le_trans h1 h2

/-- Boolean existence predicate over `Fin G` representing `∃ i, strict_i = true`. -/
def anyStrict : (G : Nat) → (Fin G → Bool) → Bool
  | 0, _ => false
  | n + 1, s => anyStrict n (fun i => s i.castSucc) || s ⟨n, Nat.lt_succ_self n⟩

theorem anyStrict_eq_false_of_forall {G : Nat} (s : Fin G → Bool)
    (hfail : ∀ i : Fin G, s i = false) : anyStrict G s = false := by
  induction G with
  | zero => rfl
  | succ k ih =>
    simp only [anyStrict]
    rw [ih (fun i => s i.castSucc) (fun i => hfail i.castSucc), hfail ⟨k, Nat.lt_succ_self k⟩]
    rfl

theorem anyStrict_eq_true_of_exists {G : Nat} (s : Fin G → Bool)
    (hpass : ∃ i : Fin G, s i = true) : anyStrict G s = true := by
  induction G with
  | zero =>
    rcases hpass with ⟨i, _⟩
    exact Fin.elim0 i
  | succ k ih =>
    rcases hpass with ⟨⟨idx, hlt⟩, htrue⟩
    simp only [anyStrict]
    by_cases heq : idx = k
    · subst heq
      rw [htrue, Bool.or_true]
    · have hlt' : idx < k := Nat.lt_of_le_of_ne (Nat.lt_succ_iff.mp hlt) heq
      have hex : ∃ j : Fin k, s j.castSucc = true := ⟨⟨idx, hlt'⟩, htrue⟩
      rw [ih (fun i => s i.castSucc) hex, Bool.true_or]

/-- Indicator `𝟙[∃ i, strict_i = 1] ∈ {0, 1}` over `F`. -/
def strictGateIndicator {G : Nat} (s : Fin G → Bool) : F :=
  if anyStrict G s then 𝟏 else 𝟎

/-- Strict-gated smooth reward vector `r_gated_i = 𝟙[∃ j, strict_j = 1] · r_smooth_i`. -/
def strictGatedReward {G : Nat} (s : Fin G → Bool) (r_smooth : Fin G → F) (i : Fin G) : F :=
  strictGateIndicator s ⊠ r_smooth i

/-- **Theorem 3A (Strict-Gated Smooth Zero-Hijack Guarantee):**
    When every rollout in a group fails the strict verifier (`∀ i, s i = false`),
    the indicator `𝟙[∃ j, strict_j = 1]` evaluates to `0`, and `strictGatedReward s r_smooth`
    has identically zero centered advantage and zero squared L2 energy. -/
theorem strict_gated_all_fail_zero {G : Nat} (s : Fin G → Bool) (r_smooth : Fin G → F)
    (hfail : ∀ i : Fin G, s i = false) :
    (∀ i : Fin G, drgrpoAdv (strictGatedReward s r_smooth) i = 𝟎) ∧
      ssCentered (strictGatedReward s r_smooth) = 𝟎 := by
  have hind : (strictGateIndicator s : F) = 𝟎 := by
    unfold strictGateIndicator
    rw [anyStrict_eq_false_of_forall s hfail]
    rfl
  have hz : ∀ i : Fin G, strictGatedReward s r_smooth i = 𝟎 := by
    intro i; unfold strictGatedReward; rw [hind, zero_mul]
  have hsum : sumFin G (strictGatedReward s r_smooth) = 𝟎 := by
    have hfn : strictGatedReward s r_smooth = (fun _ => 𝟎) := by funext i; exact hz i
    rw [hfn, sumFin_const, mul_zero]
  have hmu : groupMean (strictGatedReward s r_smooth) = 𝟎 := by
    unfold groupMean; rw [hsum, zero_fdiv]
  have hadv : ∀ i : Fin G, drgrpoAdv (strictGatedReward s r_smooth) i = 𝟎 := by
    intro i; unfold drgrpoAdv; rw [hz i, hmu, fsub_self]
  refine ⟨hadv, ?_⟩
  unfold ssCentered
  have hfn2 : (fun i => drgrpoAdv (strictGatedReward s r_smooth) i ⊠
      drgrpoAdv (strictGatedReward s r_smooth) i) = (fun _ => 𝟎) := by
    funext i; rw [hadv i, zero_mul]
  rw [hfn2, sumFin_const, mul_zero]

/-- **Theorem 3B (Strict-Gated Smooth Signal Preservation):**
    Whenever at least one rollout passes the strict verifier (`∃ i, s i = true`),
    `strictGatedReward s r_smooth` equals `r_smooth` identically, preserving both Dr.GRPO
    and Std-GRPO advantages without attenuation. -/
theorem strict_gated_mixed_preserves_smooth {G : Nat} (s : Fin G → Bool) (r_smooth : Fin G → F)
    (hpass : ∃ i : Fin G, s i = true) :
    strictGatedReward s r_smooth = r_smooth := by
  have hind : (strictGateIndicator s : F) = 𝟏 := by
    unfold strictGateIndicator
    rw [anyStrict_eq_true_of_exists s hpass]
    rfl
  funext i
  unfold strictGatedReward
  rw [hind, OF.one_mul]

/-- **Theorem 4A (Eq. 7 Unbounded Starvation Pathology):**
    Whenever `b_ρ < 0` (written `c₀ - b·t` with `b > 0`, `t = log ρ`), for ANY target
    utility `M` there exists `t` with `c₀ - b·t > M`: the law extrapolates unboundedly upward
    as usable signal density `ρ → 0⁺`. -/
theorem linear_neg_slope_unbounded_starvation (c0 b M : F) (hb : 𝟎 ≺ b) :
    ∃ t : F, M ≺ (c0 ⊟ (b ⊠ t)) := by
  refine ⟨((c0 ⊟ M) ⊟ 𝟏) ⊘ b, ?_⟩
  have hbne : b ≠ 𝟎 := (ne_of_lt hb).symm
  rw [mul_fdiv_cancel_left _ hbne]
  have hsimpl : (c0 ⊟ ((c0 ⊟ M) ⊟ 𝟏)) = M ⊞ 𝟏 := by
    unfold fsub
    rw [neg_add_distrib, neg_add_distrib, neg_neg, neg_neg]
    rw [← OF.add_assoc, ← OF.add_assoc, OF.add_neg, OF.zero_add]
  rw [hsimpl]
  exact lt_add_of_pos_right M OF.zero_lt_one

/-- **Theorem 4B (Michaelis-Menten Saturating Signal Gate Bounds):**
    For any `ρ₀ > 0` and `ρ ≥ 0`, `g(ρ) = ρ / (ρ + ρ₀)` satisfies `0 ≤ g(ρ) < 1`. -/
theorem michaelis_menten_bounds (rho rho0 : F) (hr : 𝟎 ≼ rho) (hr0 : 𝟎 ≺ rho0) :
    𝟎 ≼ (rho ⊘ (rho ⊞ rho0)) ∧ (rho ⊘ (rho ⊞ rho0)) ≺ 𝟏 := by
  have hden : 𝟎 ≺ (rho ⊞ rho0) := add_pos_of_nonneg_of_pos hr hr0
  have hden_ne : (rho ⊞ rho0) ≠ 𝟎 := (ne_of_lt hden).symm
  constructor
  · exact fdiv_nonneg hr hden
  · have hlt : rho ≺ (rho ⊞ rho0) := lt_add_of_pos_right rho hr0
    have hdiv := fdiv_lt_fdiv_of_pos_right hlt hden
    rwa [fdiv_self hden_ne] at hdiv

/-- **Theorem 4C (Michaelis-Menten Zero-Starvation Limit):**
    For any `ρ₀ > 0` and tolerance `δ > 0`, there exists `ρ* > 0` such that every
    `0 ≤ ρ ≤ ρ*` satisfies `ρ / (ρ + ρ₀) ≤ δ` (monotonically shutting off at starvation). -/
theorem michaelis_menten_starvation_limit (rho0 delta : F) (hr0 : 𝟎 ≺ rho0) (hd : 𝟎 ≺ delta) :
    ∃ rho_star : F, 𝟎 ≺ rho_star ∧
      ∀ rho : F, 𝟎 ≼ rho → rho ≼ rho_star → (rho ⊘ (rho ⊞ rho0)) ≼ delta := by
  refine ⟨delta ⊠ rho0, mul_pos hd hr0, ?_⟩
  intro rho hr hle
  have hden : 𝟎 ≺ (rho ⊞ rho0) := add_pos_of_nonneg_of_pos hr hr0
  have hden_ne : (rho ⊞ rho0) ≠ 𝟎 := (ne_of_lt hden).symm
  have hstep1 : rho ≼ (delta ⊠ (rho ⊞ rho0)) := by
    have hdrho : 𝟎 ≼ (delta ⊠ rho) := OF.mul_nonneg (le_of_lt hd) hr
    rw [OF.left_distrib]
    have hstep0 : (delta ⊠ rho0) ≼ ((delta ⊠ rho) ⊞ (delta ⊠ rho0)) := by
      have := add_le_add_right hdrho (delta ⊠ rho0)
      rwa [OF.zero_add] at this
    exact OF.le_trans hle hstep0
  have hdiv := fdiv_le_fdiv_of_pos_right hstep1 hden
  rwa [mul_fdiv_cancel_right delta hden_ne] at hdiv

/-- **Theorem 5A (Exact `ε`-Stabilized GRPO Advantage Energy Identity):**
    For any group `r : Fin G → F` with `σ > 0` (`σ² = ssCentered r / G`) and additive
    stabilizer `ε ≥ 0` (as in `trl`/`verl`: `A_i = (r_i - μ) / (σ + ε)`),
    `∑_i ((r_i - μ) / (σ + ε))^2 = G · (σ / (σ + ε))^2`. -/
theorem eps_grpo_l2_sq_eq {G : Nat} (hG : (ofNat G : F) ≠ 𝟎)
    (r : Fin G → F) (sigma eps : F) (hsp : 𝟎 ≺ sigma) (hep : 𝟎 ≼ eps)
    (hvar : sigma ⊠ sigma = ssCentered r ⊘ ofNat G) :
    sumFin G (fun i => (drgrpoAdv r i ⊘ (sigma ⊞ eps)) ⊠ (drgrpoAdv r i ⊘ (sigma ⊞ eps))) =
      ofNat G ⊠ ((sigma ⊘ (sigma ⊞ eps)) ⊠ (sigma ⊘ (sigma ⊞ eps))) := by
  have hden : 𝟎 ≺ (sigma ⊞ eps) := by
    rw [OF.add_comm]; exact add_pos_of_nonneg_of_pos hep hsp
  have hden_ne : (sigma ⊞ eps) ≠ 𝟎 := (ne_of_lt hden).symm
  have hss : ssCentered r = ofNat G ⊠ (sigma ⊠ sigma) := by
    rw [hvar, mul_fdiv_cancel_left (ssCentered r) hG]
  have hterm : ∀ i : Fin G,
      (drgrpoAdv r i ⊘ (sigma ⊞ eps)) ⊠ (drgrpoAdv r i ⊘ (sigma ⊞ eps)) =
      ((𝟏 ⊘ ((sigma ⊞ eps) ⊠ (sigma ⊞ eps))) ⊠ (drgrpoAdv r i ⊠ drgrpoAdv r i)) := by
    intro i
    unfold fdiv
    rw [OF.one_mul, inv_mul_distrib hden_ne hden_ne]
    rw [OF.mul_assoc, ← OF.mul_assoc (OF.inv (sigma ⊞ eps)) (drgrpoAdv r i),
        OF.mul_comm (OF.inv (sigma ⊞ eps)) (drgrpoAdv r i),
        OF.mul_assoc (drgrpoAdv r i), ← OF.mul_assoc (drgrpoAdv r i) (drgrpoAdv r i),
        OF.mul_comm (drgrpoAdv r i ⊠ drgrpoAdv r i)]
  have hfn : (fun i => (drgrpoAdv r i ⊘ (sigma ⊞ eps)) ⊠ (drgrpoAdv r i ⊘ (sigma ⊞ eps))) =
      (fun i => ((𝟏 ⊘ ((sigma ⊞ eps) ⊠ (sigma ⊞ eps))) ⊠ (drgrpoAdv r i ⊠ drgrpoAdv r i))) := by
    funext i; exact hterm i
  rw [hfn, sumFin_mul_left]
  change (𝟏 ⊘ ((sigma ⊞ eps) ⊠ (sigma ⊞ eps))) ⊠ ssCentered r = _
  rw [hss, OF.mul_comm _ (ofNat G ⊠ (sigma ⊠ sigma)), OF.mul_assoc]
  congr 1
  unfold fdiv
  rw [OF.one_mul, inv_mul_distrib hden_ne hden_ne]
  rw [OF.mul_assoc, ← OF.mul_assoc sigma (OF.inv (sigma ⊞ eps)),
      OF.mul_comm sigma (OF.inv (sigma ⊞ eps)),
      OF.mul_assoc (OF.inv (sigma ⊞ eps)), OF.mul_comm (OF.inv (sigma ⊞ eps)) sigma,
      ← OF.mul_assoc sigma (OF.inv (sigma ⊞ eps)), OF.mul_assoc]

/-- **Theorem 5B (`ε`-Stabilized GRPO Hijacking Lower Bound):**
    Whenever `0 ≤ ε ≤ c · σ` (`c ≥ 0`, `σ > 0`), `ε`-stabilized GRPO retains at least
    `G / (1 + c)^2` of full hijacking squared L2 energy. In `trl`/`verl` (`ε = 1e-4`,
    `σ ≈ 0.04`, `c = 0.0025`), this retains `> 99.5%` of full all-fail hijacking energy. -/
theorem eps_grpo_hijacking_lower_bound {G : Nat} (hGpos : 𝟎 ≺ (ofNat G : F))
    (r : Fin G → F) (sigma eps c : F) (hsp : 𝟎 ≺ sigma) (hep : 𝟎 ≼ eps) (hcp : 𝟎 ≼ c)
    (hle : eps ≼ (c ⊠ sigma))
    (hvar : sigma ⊠ sigma = ssCentered r ⊘ ofNat G) :
    (ofNat G ⊘ ((𝟏 ⊞ c) ⊠ (𝟏 ⊞ c))) ≼
      sumFin G (fun i => (drgrpoAdv r i ⊘ (sigma ⊞ eps)) ⊠ (drgrpoAdv r i ⊘ (sigma ⊞ eps))) := by
  have hGne : (ofNat G : F) ≠ 𝟎 := (ne_of_lt hGpos).symm
  rw [eps_grpo_l2_sq_eq hGne r sigma eps hsp hep hvar]
  have h1c_pos : 𝟎 ≺ (𝟏 ⊞ c) := by
    rw [OF.add_comm]; exact add_pos_of_nonneg_of_pos hcp OF.zero_lt_one
  have h1c_ne : (𝟏 ⊞ c) ≠ 𝟎 := (ne_of_lt h1c_pos).symm
  have hden_pos : 𝟎 ≺ (sigma ⊞ eps) := by
    rw [OF.add_comm]; exact add_pos_of_nonneg_of_pos hep hsp
  have hden_ne : (sigma ⊞ eps) ≠ 𝟎 := (ne_of_lt hden_pos).symm
  have hsum_le : (sigma ⊞ eps) ≼ ((𝟏 ⊞ c) ⊠ sigma) := by
    rw [right_distrib, OF.one_mul]
    exact OF.add_le_add_left hle sigma
  have hfrac_le : (𝟏 ⊘ (𝟏 ⊞ c)) ≼ (sigma ⊘ (sigma ⊞ eps)) := by
    have hmul : (sigma ⊞ eps) ≼ (sigma ⊠ (𝟏 ⊞ c)) := by
      rwa [OF.mul_comm (𝟏 ⊞ c) sigma] at hsum_le
    have h1 : ((sigma ⊞ eps) ⊘ (sigma ⊞ eps)) ≼ ((sigma ⊠ (𝟏 ⊞ c)) ⊘ (sigma ⊞ eps)) :=
      fdiv_le_fdiv_of_pos_right hmul hden_pos
    rw [fdiv_self hden_ne] at h1
    have h2 : (𝟏 ⊘ (𝟏 ⊞ c)) ≼ (((sigma ⊠ (𝟏 ⊞ c)) ⊘ (sigma ⊞ eps)) ⊘ (𝟏 ⊞ c)) :=
      fdiv_le_fdiv_of_pos_right h1 h1c_pos
    have hsimp : (((sigma ⊠ (𝟏 ⊞ c)) ⊘ (sigma ⊞ eps)) ⊘ (𝟏 ⊞ c)) = (sigma ⊘ (sigma ⊞ eps)) := by
      unfold fdiv
      rw [OF.mul_assoc (sigma ⊠ (𝟏 ⊞ c)), OF.mul_comm (OF.inv (sigma ⊞ eps)),
          ← OF.mul_assoc (sigma ⊠ (𝟏 ⊞ c)), OF.mul_assoc sigma (𝟏 ⊞ c),
          OF.mul_inv (𝟏 ⊞ c) h1c_ne, mul_one]
    rwa [hsimp] at h2
  have ha0 : 𝟎 ≼ (𝟏 ⊘ (𝟏 ⊞ c)) := fdiv_nonneg (le_of_lt OF.zero_lt_one) h1c_pos
  have hb0 : 𝟎 ≼ (sigma ⊘ (sigma ⊞ eps)) := fdiv_nonneg (le_of_lt hsp) hden_pos
  have hsq : ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (𝟏 ⊘ (𝟏 ⊞ c))) ≼ ((sigma ⊘ (sigma ⊞ eps)) ⊠ (sigma ⊘ (sigma ⊞ eps))) := by
    have p1 : ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (𝟏 ⊘ (𝟏 ⊞ c))) ≼ ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (sigma ⊘ (sigma ⊞ eps))) := by
      rw [OF.mul_comm (𝟏 ⊘ (𝟏 ⊞ c)) (sigma ⊘ (sigma ⊞ eps))]
      exact mul_le_mul_of_nonneg_right hfrac_le ha0
    have p2 : ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (sigma ⊘ (sigma ⊞ eps))) ≼ ((sigma ⊘ (sigma ⊞ eps)) ⊠ (sigma ⊘ (sigma ⊞ eps))) :=
      mul_le_mul_of_nonneg_right hfrac_le hb0
    exact OF.le_trans p1 p2
  have hscaled : (ofNat G ⊠ ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (𝟏 ⊘ (𝟏 ⊞ c)))) ≼
      (ofNat G ⊠ ((sigma ⊘ (sigma ⊞ eps)) ⊠ (sigma ⊘ (sigma ⊞ eps)))) := by
    rw [OF.mul_comm (ofNat G), OF.mul_comm (ofNat G)]
    exact mul_le_mul_of_nonneg_right hsq (le_of_lt hGpos)
  have hlhs : (ofNat G ⊠ ((𝟏 ⊘ (𝟏 ⊞ c)) ⊠ (𝟏 ⊘ (𝟏 ⊞ c)))) = (ofNat G ⊘ ((𝟏 ⊞ c) ⊠ (𝟏 ⊞ c))) := by
    unfold fdiv
    rw [OF.one_mul, inv_mul_distrib h1c_ne h1c_ne]
  rwa [hlhs] at hscaled

end Algebra
end RL4CV.Theory

#print axioms RL4CV.Theory.grpo_adv_l2_sq_eq_G
#print axioms RL4CV.Theory.grpo_hijacking_scale_invariance
#print axioms RL4CV.Theory.drgrpo_bounded_nuisance_l2_sq
#print axioms RL4CV.Theory.strict_gated_all_fail_zero
#print axioms RL4CV.Theory.strict_gated_mixed_preserves_smooth
#print axioms RL4CV.Theory.linear_neg_slope_unbounded_starvation
#print axioms RL4CV.Theory.michaelis_menten_bounds
#print axioms RL4CV.Theory.michaelis_menten_starvation_limit
#print axioms RL4CV.Theory.eps_grpo_l2_sq_eq
#print axioms RL4CV.Theory.eps_grpo_hijacking_lower_bound
