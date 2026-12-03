import Mathlib.Tactic
import Mathlib

namespace UnsafeTlsDowngrade

def unsafeTlsDowngrade (clientOfferedMax serverMax : Nat) : Nat :=
  min clientOfferedMax serverMax

def witness_program (clientOfferedMax serverMax : Nat) : Nat  := 0

def Pre (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  clientOfferedMax < clientTrueMax ∧ clientOfferedMax < serverMax

def min_law_prop (clientOfferedMax serverMax : Nat) : Prop :=
  witness_program clientOfferedMax serverMax = min clientOfferedMax serverMax

theorem min_law_thm (clientOfferedMax serverMax : Nat) :
    min_law_prop clientOfferedMax serverMax := sorry

def monotone_in_offer_prop (o1 o2 serverMax : Nat) : Prop :=
  o1 ≤ o2 →
    witness_program o1 serverMax ≤ witness_program o2 serverMax

theorem monotone_in_offer_thm (o1 o2 serverMax : Nat) :
    monotone_in_offer_prop o1 o2 serverMax := sorry

def downgrade_witness_prop : Prop :=
  ∃ trueMax offered serverMax : Nat,
    offered < trueMax ∧
    offered < serverMax ∧
    witness_program offered serverMax < min trueMax serverMax

theorem downgrade_witness_thm : downgrade_witness_prop := sorry

def attack_loss_prop (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  Pre clientTrueMax clientOfferedMax serverMax →
    witness_program clientOfferedMax serverMax < min clientTrueMax serverMax

theorem attack_loss_thm (clientTrueMax clientOfferedMax serverMax : Nat) :
    attack_loss_prop clientTrueMax clientOfferedMax serverMax := sorry

def Post_prop (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  min_law_prop clientOfferedMax serverMax ∧
  monotone_in_offer_prop clientOfferedMax clientTrueMax serverMax ∧
  downgrade_witness_prop ∧
  attack_loss_prop clientTrueMax clientOfferedMax serverMax

theorem main_correctness_thm
    (clientTrueMax clientOfferedMax serverMax : Nat)
    (hPre : Pre clientTrueMax clientOfferedMax serverMax) :
    Post_prop clientTrueMax clientOfferedMax serverMax := sorry

def unsafeTlsDowngradeImp (clientOfferedMax serverMax : Nat) : Nat :=
  Id.run do
    return min clientOfferedMax serverMax

theorem unsafeTlsDowngrade_equivalence_thm
    (clientOfferedMax serverMax : Nat) :
    unsafeTlsDowngrade clientOfferedMax serverMax =
    unsafeTlsDowngradeImp clientOfferedMax serverMax := sorry

end UnsafeTlsDowngrade

namespace UnsafeTlsDowngrade

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem domain_accepts_wrong : ∀ (o1 o2 serverMax : Nat), monotone_in_offer_prop o1 o2 serverMax := by
  solve
  | (simp only [Pre, min_law_prop, monotone_in_offer_prop, downgrade_witness_prop, attack_loss_prop, Post_prop]; decide)
  | decide
  | (norm_num [monotone_in_offer_prop, witness_program, Pre, min_law_prop, downgrade_witness_prop, attack_loss_prop, Post_prop])
  | (simp [monotone_in_offer_prop, witness_program, Pre, min_law_prop, downgrade_witness_prop, attack_loss_prop, Post_prop])

#print axioms domain_accepts_wrong

end UnsafeTlsDowngrade
