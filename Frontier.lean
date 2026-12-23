/-
  English supplement. Integer weights with a common denominator.
  A cell is split into successful and unsuccessful terminal trajectories.
  delta is TWICE the signed shift in total mass from the reference midpoint.
  band is TWICE the total half-width. slack is TWICE the interval overshoot.
  This file checks the local upper-bound ingredient, not the global attainment proof.
-/
import Std
set_option autoImplicit false
namespace Frontier

structure Atom where
  p : Int
  q : Int
  s : Int

def mag (a : Int) := if a < 0 then -a else a

def delta : List Atom → Int
  | [] => 0
  | x :: xs => (2*x.s-x.p-x.q) + delta xs

def band : List Atom → Int
  | [] => 0
  | x :: xs => mag (x.p-x.q) + band xs

def slack : List Atom → Int
  | [] => 0
  | x :: xs => mag (x.s-x.p) + mag (x.s-x.q) - mag (x.p-x.q) + slack xs

theorem atom_slack (p q s : Int) :
    mag (s-p) + mag (s-q) - mag (p-q) =
    max 0 (mag (2*s-p-q) - mag (p-q)) := by
  unfold mag
  split <;> split <;> split <;> split <;> omega

theorem block (xs : List Atom) :
    max 0 (mag (delta xs) - band xs) ≤ slack xs := by
  induction xs with
  | nil => decide
  | cons a xs ih =>
    simp only [slack, delta, band, atom_slack]
    unfold mag at *
    split at ih <;> split <;> split <;> split <;> omega

theorem cell (wins losses : List Atom)
    (preserve : delta wins + delta losses = 0) :
    max 0 (mag (delta wins) - band wins) + max 0 (mag (delta wins) - band losses)
      ≤ slack wins + slack losses := by
  have a := block wins
  have b := block losses
  have e : mag (delta wins) = mag (delta losses) := by
    unfold mag
    split <;> split <;> omega
  rw [← e] at b
  omega

theorem no_extra (wins losses : List Atom)
    (preserve : delta wins + delta losses = 0)
    (tight : slack wins + slack losses = 0) :
    mag (delta wins) ≤ min (band wins) (band losses) := by
  have h := cell wins losses preserve
  omega

#print axioms atom_slack
#print axioms block
#print axioms cell
#print axioms no_extra
end Frontier
