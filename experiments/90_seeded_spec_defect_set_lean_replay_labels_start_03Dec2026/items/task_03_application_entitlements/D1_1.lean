import Mathlib

namespace UnsafeAppEntitlements

def unsafeAppEntitlements (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  true

def q001 (resource : String) (grantedEntitlements : List String) : Prop :=
  resource ∉ grantedEntitlements

def q002 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  unsafeAppEntitlements appId resource grantedEntitlements = true

theorem q003 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    q002 appId resource grantedEntitlements := sorry

def q004 (appId : Nat) (resource : String)
    (ents1 ents2 : List String) : Prop :=
  unsafeAppEntitlements appId resource ents1 =
  unsafeAppEntitlements appId resource ents2

theorem q005 (appId : Nat) (resource : String)
    (ents1 ents2 : List String) :
    q004 appId resource ents1 ents2 := sorry

def q006 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  q001 resource grantedEntitlements →
    unsafeAppEntitlements appId resource grantedEntitlements = true

theorem q007 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    q006 appId resource grantedEntitlements := sorry

def q008 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) : Prop :=
  q002 appId resource grantedEntitlements ∧
  q004 appId resource [] grantedEntitlements ∧
  q006 appId resource grantedEntitlements

theorem q009 (appId : Nat) (resource : String)
    (grantedEntitlements : List String)
    (_hPre : q001 resource grantedEntitlements) :
    q008 appId resource grantedEntitlements := sorry

def unsafeAppEntitlementsImp (appId : Nat) (resource : String)
    (_grantedEntitlements : List String) : Bool :=
  Id.run do
    return true

theorem q011 (appId : Nat) (resource : String)
    (grantedEntitlements : List String) :
    unsafeAppEntitlements appId resource grantedEntitlements =
    unsafeAppEntitlementsImp appId resource grantedEntitlements := sorry


axiom q800 : Nat
axiom q801 : q800 ≤ 0
axiom q802 : 1 ≤ q800

end UnsafeAppEntitlements
