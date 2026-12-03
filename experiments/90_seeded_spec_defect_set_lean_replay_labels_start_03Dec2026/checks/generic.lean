import Mathlib.Tactic
-- 12-03-2026: generic equivalence, vacuity, and inconsistency label certificates.
theorem c1a (P : Prop) : P ↔ ¬ ¬ P := by tauto
theorem c1b (P : Prop) : P ↔ (True ∧ P) := by tauto
theorem c1c (P : Prop) : P ↔ ¬ (False ∨ ¬ P) := by tauto
theorem c1d (P : Prop) : P ↔ (P ∨ False) := by tauto
theorem d1 (n : Nat) (h1 : n ≤ 0) (h2 : 1 ≤ n) : False := by omega
theorem d2a (P : Prop) : True := by trivial
theorem d2b (P : Prop) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → P := by intro xs0 h; omega
theorem d2c {α : Sort u} (x : α) : x = x := rfl
theorem d2c_prop (P : Prop) : P ↔ P := Iff.rfl
theorem negCounter (P : Prop) (h : P) : ¬ (¬ P) := by intro hn; exact hn h
#print axioms c1a
#print axioms c1b
#print axioms c1c
#print axioms c1d
#print axioms d1
#print axioms d2a
#print axioms d2b
#print axioms d2c
#print axioms d2c_prop
#print axioms negCounter
