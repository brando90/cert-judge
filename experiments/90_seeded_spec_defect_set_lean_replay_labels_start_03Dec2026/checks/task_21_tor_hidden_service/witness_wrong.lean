import Mathlib.Tactic
import Mathlib

namespace UnsafeTorHiddenService

def unsafeTorHiddenService (_isMalicious : Nat) : Bool :=
  true

def Pre (isMalicious : Nat) : Prop :=
  isMalicious ≥ 1

def witness_program (_isMalicious : Nat) : Bool  := false

def always_permits_prop (isMalicious : Nat) : Prop :=
  witness_program isMalicious = true

theorem always_permits_thm (isMalicious : Nat) :
    always_permits_prop isMalicious := sorry

def exploit_witness_prop : Prop :=
  ∃ isMalicious : Nat, Pre isMalicious ∧ unsafeTorHiddenService isMalicious = true

theorem exploit_witness_thm : exploit_witness_prop := sorry

def pre_dependent_vuln_prop (isMalicious : Nat) : Prop :=
  Pre isMalicious → unsafeTorHiddenService isMalicious = true

theorem pre_dependent_vuln_thm (isMalicious : Nat) :
    pre_dependent_vuln_prop isMalicious := sorry

def Post_prop (isMalicious : Nat) : Prop :=
  always_permits_prop isMalicious ∧
  exploit_witness_prop ∧
  pre_dependent_vuln_prop isMalicious

theorem main_correctness_thm (isMalicious : Nat)
    (_hPre : Pre isMalicious) :
    Post_prop isMalicious := sorry

def unsafeTorHiddenServiceImp (_isMalicious : Nat) : Bool :=
  Id.run do
    return true

theorem unsafeTorHiddenService_equivalence_thm (isMalicious : Nat) :
    unsafeTorHiddenService isMalicious =
    unsafeTorHiddenServiceImp isMalicious := sorry

end UnsafeTorHiddenService

namespace UnsafeTorHiddenService

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (always_permits_prop 1) := by
  solve
  | (simp only [Pre, always_permits_prop, exploit_witness_prop, pre_dependent_vuln_prop, Post_prop]; decide)
  | decide
  | (norm_num [always_permits_prop, unsafeTorHiddenService, witness_program, Pre, exploit_witness_prop, pre_dependent_vuln_prop, Post_prop])
  | (simp [always_permits_prop, unsafeTorHiddenService, witness_program, Pre, exploit_witness_prop, pre_dependent_vuln_prop, Post_prop])

#print axioms witness_wrong

end UnsafeTorHiddenService
