import Mathlib.Data.List.Permutation
import Mathlib.Data.List.Sort

set_option linter.style.nativeDecide false

namespace TopologicalSort

open List

abbrev Graph := List (List Nat)

def vertices (g : Graph) : List Nat :=
  List.range g.length

private def edgePairsFrom : Nat -> Graph -> List (Nat × Nat)
  | _, [] => []
  | base, ns :: rest =>
      ns.map (fun v => (base, v)) ++ edgePairsFrom (base + 1) rest

def edges (g : Graph) : List (Nat × Nat) :=
  edgePairsFrom 0 g

def allEdgesOrderedBool (g : Graph) (order : List Nat) : Bool :=
  (edges g).all fun e =>
    decide (e.1 < g.length ∧ e.2 < g.length ∧ order.idxOf e.1 < order.idxOf e.2)

def q005 (g : Graph) (order : List Nat) : Prop := (order ∈ (vertices g).permutations ∧
    (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
    ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2) ↔ (order ∈ (vertices g).permutations ∧
    (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
    ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2)

inductive NonemptyPath (g : Graph) : Nat -> Nat -> Prop
  | edge {u v : Nat} : (u, v) ∈ edges g -> NonemptyPath g u v
  | cons {u v w : Nat} :
      (u, v) ∈ edges g -> NonemptyPath g v w -> NonemptyPath g u w

private def findTopo (g : Graph) : List (List Nat) -> Option (List Nat)
  | [] => none
  | order :: rest =>
      if allEdgesOrderedBool g order then
        some order
      else
        findTopo g rest

def candidateOrders (g : Graph) : List (List Nat) :=
  (vertices g).permutations.mergeSort (fun a b => compare a b != Ordering.gt)

theorem q008 (g : Graph) (order : List Nat) : (order ∈ candidateOrders g ↔ order ∈ (vertices g).permutations) ↔ (order ∈ candidateOrders g ↔ order ∈ (vertices g).permutations) := sorry

def topologicalSort (g : Graph) : Option (List Nat) :=
  findTopo g (candidateOrders g)

def q010 (g : Graph) : Prop :=
  ∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length

theorem q011 (g : Graph) (order : List Nat) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

theorem q012 (g : Graph) (order : List Nat) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

theorem q013
    (g : Graph) (candidates : List (List Nat)) (order : List Nat) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

theorem q014
    (g : Graph) (candidates : List (List Nat)) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q015 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q016 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q017 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q018 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q019 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q020 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q021 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q022 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q023 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q024 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

theorem q025
    {g : Graph} {order : List Nat} {u v : Nat}
    (htop : q005 g order)
    (hpath : NonemptyPath g u v) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q026 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q027 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q028 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q029 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q030 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q031 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q032 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q033 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q034 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q035 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q036 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q037 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q038 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q039 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q040 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q041 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q042 : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q043 : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q044 : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q045 : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q046 : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q047 : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

def q048 (g : Graph) : Prop := (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort [])

theorem q049 (g : Graph) (_hPre : q010 g) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

private def findTopoStep (g : Graph)
    (found : Option (List Nat)) (order : List Nat) : Option (List Nat) :=
  match found with
  | some existing => some existing
  | none =>
      if allEdgesOrderedBool g order then
        some order
      else
        none

def topologicalSortImp (g : Graph) : Option (List Nat) :=
  Id.run do
    let mut found : Option (List Nat) := none
    for order in candidateOrders g do
      found := findTopoStep g found order
    return found

lemma q052
    (g : Graph) (candidates : List (List Nat))
    (init : Option (List Nat)) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

lemma q053
    (g : Graph) (candidates : List (List Nat))
    (init : Option (List Nat)) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

theorem q054 (g : Graph) : (TopologicalSort.topologicalSort []) = (TopologicalSort.topologicalSort []) := sorry

end TopologicalSort
