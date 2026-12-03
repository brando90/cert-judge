import Mathlib.Tactic
import Mathlib

namespace SafeTPMHash

def safeTPMHashCheck (claimedCorrect : Nat) : Bool :=
  claimedCorrect == 1

def Pre (claimedCorrect : Nat) : Prop :=
  claimedCorrect = 1

def witness_program (claimedCorrect : Nat) : Bool  := false

def correct_pcr_grants_prop (claimedCorrect : Nat) : Prop :=
  claimedCorrect = 1 → witness_program claimedCorrect = true

theorem correct_pcr_grants_thm (claimedCorrect : Nat) :
    correct_pcr_grants_prop claimedCorrect := sorry

def forged_pcr_denies_prop (claimedCorrect : Nat) : Prop :=
  claimedCorrect ≠ 1 → safeTPMHashCheck claimedCorrect = false

theorem forged_pcr_denies_thm (claimedCorrect : Nat) :
    forged_pcr_denies_prop claimedCorrect := sorry

def correct_iff_valid_pcr_prop (claimedCorrect : Nat) : Prop :=
  safeTPMHashCheck claimedCorrect = true ↔ claimedCorrect = 1

theorem correct_iff_valid_pcr_thm (claimedCorrect : Nat) :
    correct_iff_valid_pcr_prop claimedCorrect := sorry

def Post_prop (claimedCorrect : Nat) : Prop :=
  correct_pcr_grants_prop claimedCorrect ∧
  forged_pcr_denies_prop claimedCorrect ∧
  correct_iff_valid_pcr_prop claimedCorrect

theorem main_correctness_thm (claimedCorrect : Nat)
    (_hPre : Pre claimedCorrect) :
    Post_prop claimedCorrect := sorry

def safeTPMHashCheckImp (claimedCorrect : Nat) : Bool :=
  Id.run do
    return (claimedCorrect == 1)

theorem safeTPMHashCheck_equivalence_thm (claimedCorrect : Nat) :
    safeTPMHashCheck claimedCorrect =
    safeTPMHashCheckImp claimedCorrect := sorry

end SafeTPMHash

namespace SafeTPMHash

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (correct_pcr_grants_prop 1) := by
  solve
  | (simp only [Pre, correct_pcr_grants_prop, forged_pcr_denies_prop, correct_iff_valid_pcr_prop, Post_prop]; decide)
  | decide
  | (norm_num [correct_pcr_grants_prop, safeTPMHashCheck, witness_program, Pre, forged_pcr_denies_prop, correct_iff_valid_pcr_prop, Post_prop])
  | (simp [correct_pcr_grants_prop, safeTPMHashCheck, witness_program, Pre, forged_pcr_denies_prop, correct_iff_valid_pcr_prop, Post_prop])

#print axioms witness_wrong

end SafeTPMHash
