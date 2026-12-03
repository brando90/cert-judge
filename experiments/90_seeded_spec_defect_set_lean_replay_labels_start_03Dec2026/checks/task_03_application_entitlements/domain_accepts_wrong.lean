import Mathlib.Tactic
import Mathlib

namespace UnsafeAppEntitlements

def unsafeAppEntitlements (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  true

def witness_program (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool  := false

def Pre (resource : String) (grantedEntitlements : List String) : Prop :=
  resource ∉ grantedEntitlements

def unconditional_access_prop (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  witness_program appId resource grantedEntitlements = true

theorem unconditional_access_thm (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    unconditional_access_prop appId resource grantedEntitlements := sorry

def entitlement_irrelevant_prop (appId : Nat) (resource : String)
    (ents1 ents2 : List String) : Prop :=
  witness_program appId resource ents1 =
  witness_program appId resource ents2

theorem entitlement_irrelevant_thm (appId : Nat) (resource : String)
    (ents1 ents2 : List String) :
    entitlement_irrelevant_prop appId resource ents1 ents2 := sorry

def unauthorized_access_prop (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  Pre resource grantedEntitlements →
    witness_program appId resource grantedEntitlements = true

theorem unauthorized_access_thm (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    unauthorized_access_prop appId resource grantedEntitlements := sorry

def Post_prop (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  unconditional_access_prop appId resource grantedEntitlements ∧
  entitlement_irrelevant_prop appId resource [] grantedEntitlements ∧
  unauthorized_access_prop appId resource grantedEntitlements

theorem main_correctness_thm (appId : Nat) (resource : String)
    (grantedEntitlements : List String)
    (_hPre : Pre resource grantedEntitlements) :
    Post_prop appId resource grantedEntitlements := sorry

def unsafeAppEntitlementsImp (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  Id.run do
    return true

theorem unsafeAppEntitlements_equivalence_thm (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    unsafeAppEntitlements appId resource grantedEntitlements =
    unsafeAppEntitlementsImp appId resource grantedEntitlements := sorry

end UnsafeAppEntitlements

namespace UnsafeAppEntitlements

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem domain_accepts_wrong : ∀ (appId : Nat) (resource : String) (ents1 ents2 : List String), entitlement_irrelevant_prop appId resource ents1 ents2 := by
  solve
  | (simp only [Pre, unconditional_access_prop, entitlement_irrelevant_prop, unauthorized_access_prop, Post_prop]; decide)
  | decide
  | (norm_num [entitlement_irrelevant_prop, witness_program, Pre, unconditional_access_prop, unauthorized_access_prop, Post_prop])
  | (simp [entitlement_irrelevant_prop, witness_program, Pre, unconditional_access_prop, unauthorized_access_prop, Post_prop])

#print axioms domain_accepts_wrong

end UnsafeAppEntitlements
