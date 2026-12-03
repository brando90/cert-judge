import Mathlib

namespace UnsafeAppEntitlements

def unsafeAppEntitlements (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  true

def q001 (resource : String) (grantedEntitlements : List String) : Prop :=
  resource ∉ grantedEntitlements

def q002 (appId : Nat) (resource : String)
    (ents1 ents2 : List String) : Prop :=
  unsafeAppEntitlements appId resource ents1 =
  unsafeAppEntitlements appId resource ents2

theorem q003 (appId : Nat) (resource : String)
    (ents1 ents2 : List String) :
    q002 appId resource ents1 ents2 := sorry

def unsafeAppEntitlementsImp (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  Id.run do
    return true

end UnsafeAppEntitlements
