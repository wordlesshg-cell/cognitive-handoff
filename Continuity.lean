/-
  Continuity.lean   |  Lean 4.15.0, only Std
  Standalone model statements. No assertions about phenomenal experience.
  Check with: lean Continuity.lean
-/
import Std
set_option autoImplicit false
namespace Continuity

/- I. Online replacement. The decoder and physical update depend on the tick.
   Commutation on valid states + preservation of validity suffices. -/
def evolve {X U : Type} (F : Nat → X → U → X) (t : Nat) (x : X) : List U → X
  | [] => x
  | u :: us => evolve F (t+1) (F t x u) us

theorem transfer {X S U : Type} (F : Nat → X → U → X) (M : S → U → S)
    (D : Nat → X → S) (ok : Nat → X → Prop)
    (closed : ∀ t x u, ok t x → ok (t+1) (F t x u))
    (step : ∀ t x u, ok t x → D (t+1) (F t x u) = M (D t x) u)
    (us : List U) (t : Nat) (x : X) (hx : ok t x) :
    D (t + us.length) (evolve F t x us) = evolve (fun _ => M) t (D t x) us := by
  induction us generalizing t x with
  | nil => rfl
  | cons u us ih =>
    simp only [List.length_cons, evolve]
    rw [show t + (us.length + 1) = (t+1) + us.length by omega,
        ih (t+1) (F t x u) (closed t x u hx), step t x u hx]

/- A duplicate may evolve with the same input. Projecting the first copy does
   not reveal the number of active copies. -/
theorem copy_projection {S U : Type} (M : S → U → S) (us : List U) (x y : S) :
    (evolve (fun _ (p : S × S) u => (M p.1 u, M p.2 u)) 0 (x,y) us).1 =
    evolve (fun _ => M) 0 x us := by
  exact transfer (fun _ (p : S × S) u => (M p.1 u, M p.2 u)) M
    (fun _ => Prod.fst) (fun _ _ => True) (by intros; trivial)
    (by intros; rfl) us 0 (x,y) trivial

/- Concrete directed four-cell ring. Slots which have no owner on a
   given carrier are absent (none), and cannot hold an inactive snapshot. -/
inductive Slot where | xa | ma | xb | mb
  deriving DecidableEq, Repr
open Slot
abbrev Core := Slot → Bool
abbrev Board := Slot → Option Bool
abbrev Pair := Board × Board
def order : Slot → Nat
  | xa => 0
  | ma => 1
  | xb => 2
  | mb => 3
def ring (x : Core) (u : Bool × Bool) : Core
  | xa => x xa ^^ x mb ^^ u.1
  | ma => x xa
  | xb => x xb ^^ x ma ^^ u.2
  | mb => x xb
def route (t : Nat) (x : Core) : Pair :=
  (fun i => if order i < t then none else some (x i),
   fun i => if order i < t then some (x i) else none)
def decode (t : Nat) (p : Pair) : Core := fun i =>
  (if order i < t then p.2 i else p.1 i).getD false
theorem read_route (t : Nat) (x : Core) : decode t (route t x) = x := by
  funext i
  by_cases h : order i < t <;> simp [decode,route,h]
theorem sole_owner (t : Nat) (x : Core) (i : Slot) :
    ((route t x).1 i = some (x i) ∧ (route t x).2 i = none) ∨
    ((route t x).2 i = some (x i) ∧ (route t x).1 i = none) := by
  by_cases h : order i < t <;> simp [route,h]
theorem retired (t : Nat) (ht : 4 ≤ t) (x : Core) (i : Slot) :
    (route t x).1 i = none ∧ (route t x).2 i = some (x i) := by
  have h : order i < t := by cases i <;> simp [order] <;> omega
  simp [route,h]
def advance (t : Nat) (p : Pair) (u : Bool × Bool) :=
  route (t+1) (ring (decode t p) u)
theorem online (x : Core) (us : List (Bool × Bool)) :
    decode us.length (evolve advance 0 (route 0 x) us) =
      evolve (fun _ => ring) 0 x us := by
  have h := transfer advance ring decode (fun _ _ => True) (by intros; trivial)
    (by intros; simp [advance,read_route]) us 0 (route 0 x) trivial
  simpa [read_route] using h
theorem no_stale (x : Core) (us : List (Bool × Bool)) :
    evolve advance 0 (route 0 x) us = route us.length (evolve (fun _ => ring) 0 x us) := by
  have canonical (t : Nat) (p : Pair) (xs : List (Bool × Bool))
      (hp : route t (decode t p) = p) :
      route (t+xs.length) (decode (t+xs.length) (evolve advance t p xs)) =
        evolve advance t p xs := by
    induction xs generalizing t p with
    | nil => exact hp
    | cons u xs ih =>
      simp only [List.length_cons,evolve]
      rw [show t + (xs.length + 1) = (t+1) + xs.length by omega]
      exact ih (t+1) (advance t p u) (by simp [advance,read_route])
  have h := canonical 0 (route 0 x) us (by simp [read_route])
  rw [Nat.zero_add,online] at h
  exact h.symm
#print axioms read_route
#print axioms sole_owner
#print axioms retired
#print axioms online
#print axioms no_stale

/- II. Toy readout. A single-site toggle changes the output but can leave
   the two history-conditioned responses identical. -/
def readBit (r s c : Bool) := c && (r ^^ s)
theorem cancel (v : Bool) :
    readBit v v true = false ∧ readBit (!v) v true = true ∧
    readBit true v true = !v := by cases v <;> decide
theorem storage_with_silent_read :
    (false,false) ≠ (true,true) ∧
    readBit false false true = readBit true true true ∧
    readBit true false true ≠ readBit false false true := by decide

/- Finite weights with common denominators, scaled to integers. -/
def sumI {X : Type} (xs : List X) (f : X → Int) : Int :=
  (xs.map f).sum
theorem subI {X : Type} (xs : List X) (f g : X → Int) :
    sumI xs (fun x => f x - g x) = sumI xs f - sumI xs g := by
  induction xs with
  | nil => simp [sumI]
  | cons a l ih =>
    simp only [sumI, List.map_cons, List.sum_cons] at *
    omega

theorem kernel_zero {X Y : Type} (xs : List X) (p q : X → Int) (K : X → Y → Int) :
    (∀ y, sumI xs (fun x => p x * K x y) = sumI xs (fun x => q x * K x y)) ↔
    (∀ y, sumI xs (fun x => (p x - q x) * K x y) = 0) := by
  have id (y : Y) :
      sumI xs (fun x => (p x - q x) * K x y) =
      sumI xs (fun x => p x * K x y) - sumI xs (fun x => q x * K x y) := by
    simp only [Int.sub_mul]
    exact subI xs _ _
  constructor
  · intro h y
    rw [id, h y]; omega
  · intro h y
    have h' := h y
    rw [id] at h'
    omega

/- III. Total variation minimax on a finite list. Work at twice the common
   scale to make midpoints exact, without division or rounding. -/
def mag (a : Int) := if 0 ≤ a then a else -a
def l1 {X : Type} (xs : List X) (p q : X → Int) :=
  sumI xs (fun x => mag (p x - q x))
theorem triangle {X : Type} (xs : List X) (p q z : X → Int) :
    l1 xs p q ≤ l1 xs p z + l1 xs q z := by
  induction xs with
  | nil => simp [l1,sumI]
  | cons a l ih =>
    have one : mag (p a - q a) ≤ mag (p a - z a) + mag (q a - z a) := by
      simp only [mag]; split <;> split <;> split <;> omega
    simp only [l1,sumI,List.map_cons,List.sum_cons] at *
    omega

theorem midpoint {X : Type} (xs : List X) (p q : X → Int) :
    l1 xs (fun x => 2*p x) (fun x => p x + q x) = l1 xs p q ∧
    l1 xs (fun x => 2*q x) (fun x => p x + q x) = l1 xs p q ∧
    l1 xs (fun x => 2*p x) (fun x => 2*q x) = 2*l1 xs p q := by
  induction xs with
  | nil => simp [l1,sumI]
  | cons a l ih =>
    have one (u v : Int) : mag (2*u-(u+v)) = mag (u-v) ∧
        mag (2*v-(u+v)) = mag (u-v) ∧ mag (2*u-2*v) = 2*mag (u-v) := by
      simp only [mag]; split <;> split <;> split <;> split <;> omega
    have o := one (p a) (q a)
    simp only [l1,sumI,List.map_cons,List.sum_cons] at *
    omega

theorem minimax {X : Type} (xs : List X) (p q z : X → Int) :
    max (l1 xs (fun x => 2*p x) (fun x => p x+q x))
        (l1 xs (fun x => 2*q x) (fun x => p x+q x)) ≤
    max (l1 xs (fun x => 2*p x) z) (l1 xs (fun x => 2*q x) z) := by
  have h := triangle xs (fun x => 2*p x) (fun x => 2*q x) z
  have m := midpoint xs p q
  omega

/- IV. Count stopped strings and the number of successful full length
   Bernoulli strings including unused tails. -/
def stopped (k : Nat) (z : Int) : Nat :=
  match k with
  | 0 => 1
  | n+1 => if z = 4 ∨ z = -4 then 1 else stopped n (z+1) + stopped n (z-1)
def wins (k : Nat) (z : Int) : Nat :=
  match k with
  | 0 => if z = 4 ∨ z = -4 then 1 else 0
  | n+1 => if z = 4 ∨ z = -4 then 2^(n+1) else wins n (z+1) + wins n (z-1)
set_option maxRecDepth 4096 in
theorem walk8 : stopped 8 0 = 202 ∧ wins 8 0 = 92 ∧ 92*64 = 23*2^8 := by decide

#print axioms transfer
#print axioms copy_projection
#print axioms cancel
#print axioms storage_with_silent_read
#print axioms subI
#print axioms kernel_zero
#print axioms triangle
#print axioms midpoint
#print axioms minimax
#print axioms walk8
/- V. Can the enlarged process continue from the surviving state alone?
   X may be a subtype of reachable configurations. W may itself be a
   function assigning a whole output trace to each allowed future test. -/
theorem handoff_criterion {X B W : Type} (keep : X → B) (future : X → W) (fallback : W) :
    (∃ resume : B → W, ∀ x, resume (keep x) = future x) ↔
    (∀ x y, keep x = keep y → future x = future y) := by
  constructor
  · rintro ⟨resume,h⟩ x y same
    rw [← h x, ← h y, same]
  · intro h
    classical
    let resume : B → W := fun b =>
      if hb : ∃ x, keep x = b then future (Classical.choose hb) else fallback
    refine ⟨resume, ?_⟩
    intro x
    have hx : ∃ y, keep y = keep x := ⟨x, rfl⟩
    simp only [resume, dif_pos hx]
    exact h _ _ (Classical.choose_spec hx)

/- Old site owns x, extension owns m. Read m now and on the next tick. -/
def joinedStep (s : Bool × Bool) (u : Bool) : Bool × Bool :=
  (s.1 ^^ s.2 ^^ u, s.1)
def twoReads (s : Bool × Bool) : Bool × Bool := (s.2, (joinedStep s false).2)
theorem extension_missing :
    ¬ ∃ resume : Bool → Bool × Bool, ∀ s : Bool × Bool, resume s.2 = twoReads s := by
  rintro ⟨resume, h⟩
  have bad : twoReads (true,false) = twoReads (false,false) :=
    (h (true,false)).symm.trans (h (false,false))
  exact (by decide : twoReads (true,false) ≠ twoReads (false,false)) bad

theorem extension_injective {B : Type} (keep : Bool × Bool → B) (resume : B → Bool × Bool)
    (h : ∀ s, resume (keep s) = twoReads s) : ∀ a b, keep a = keep b → a = b := by
  rintro ⟨x,m⟩ ⟨y,n⟩ he
  have e := (h (x,m)).symm.trans ((congrArg resume he).trans (h (y,n)))
  exact Prod.ext (congrArg Prod.snd e) (congrArg Prod.fst e)

#print axioms handoff_criterion
#print axioms extension_missing
#print axioms extension_injective
end Continuity
