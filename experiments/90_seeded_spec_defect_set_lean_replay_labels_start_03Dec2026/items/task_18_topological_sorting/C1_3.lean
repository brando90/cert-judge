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

def q005 (g : Graph) (order : List Nat) : Prop :=
  order ∈ (vertices g).permutations ∧
    (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
    ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2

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

theorem q008 (g : Graph) (order : List Nat) : ¬ (False ∨ ¬ (order ∈ candidateOrders g ↔ order ∈ (vertices g).permutations)) := sorry

def topologicalSort (g : Graph) : Option (List Nat) :=
  findTopo g (candidateOrders g)

def q010 (g : Graph) : Prop :=
  ∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length

theorem q011 (g : Graph) (order : List Nat) : ¬ (False ∨ ¬ (allEdgesOrderedBool g order = true ->
      (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
        ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2)) := sorry

theorem q012 (g : Graph) (order : List Nat) : ¬ (False ∨ ¬ ((∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ->
    (∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2) ->
      allEdgesOrderedBool g order = true)) := sorry

theorem q013
    (g : Graph) (candidates : List (List Nat)) (order : List Nat) : ¬ (False ∨ ¬ (findTopo g candidates = some order ->
      order ∈ candidates ∧
        (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
        ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2)) := sorry

theorem q014
    (g : Graph) (candidates : List (List Nat)) : ¬ (False ∨ ¬ (findTopo g candidates = none ->
      ∀ order, order ∈ candidates ->
        (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ->
        (∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2) ->
          False)) := sorry

def q015 (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> q005 g order

theorem q016 (g : Graph) : ¬ (False ∨ ¬ (q015 g)) := sorry

def q017 (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.Perm (vertices g)

theorem q018 (g : Graph) : ¬ (False ∨ ¬ (q017 g)) := sorry

def q019 (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.length = g.length

theorem q020 (g : Graph) : ¬ (False ∨ ¬ (q019 g)) := sorry

def q021 (g : Graph) : Prop :=
  ∀ order v, topologicalSort g = some order -> (v ∈ order ↔ v < g.length)

theorem q022 (g : Graph) : ¬ (False ∨ ¬ (q021 g)) := sorry

def q023 (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.Nodup

theorem q024 (g : Graph) : ¬ (False ∨ ¬ (q023 g)) := sorry

theorem q025
    {g : Graph} {order : List Nat} {u v : Nat}
    (htop : q005 g order)
    (hpath : NonemptyPath g u v) : ¬ (False ∨ ¬ (order.idxOf u < order.idxOf v)) := sorry

def q026 (g : Graph) : Prop :=
  ∀ order u v, topologicalSort g = some order -> NonemptyPath g u v ->
    order.idxOf u < order.idxOf v

theorem q027 (g : Graph) : ¬ (False ∨ ¬ (q026 g)) := sorry

def q028 (g : Graph) : Prop :=
  ∀ order e, topologicalSort g = some order -> e ∈ edges g ->
    order.idxOf e.1 < order.idxOf e.2

theorem q029 (g : Graph) : ¬ (False ∨ ¬ (q028 g)) := sorry

def q030 (g : Graph) : Prop :=
  topologicalSort g = none -> ∀ order, q005 g order -> False

theorem q031 (g : Graph) : ¬ (False ∨ ¬ (q030 g)) := sorry

def q032 (g : Graph) : Prop :=
  (∃ order, q005 g order) ↔ ∃ order, topologicalSort g = some order

theorem q033 (g : Graph) : ¬ (False ∨ ¬ (q032 g)) := sorry

def q034 (g : Graph) : Prop :=
  topologicalSort g = none ↔ ∀ order, q005 g order -> False

theorem q035 (g : Graph) : ¬ (False ∨ ¬ (q034 g)) := sorry

def q036 (g : Graph) : Prop :=
  ∀ e, e ∈ edges g -> ¬ (e.1 < g.length ∧ e.2 < g.length) ->
    topologicalSort g = none

theorem q037 (g : Graph) : ¬ (False ∨ ¬ (q036 g)) := sorry

def q038 (g : Graph) : Prop :=
  ∀ v, (v, v) ∈ edges g -> topologicalSort g = none

theorem q039 (g : Graph) : ¬ (False ∨ ¬ (q038 g)) := sorry

def q040 (g : Graph) : Prop :=
  ∀ v, NonemptyPath g v v -> topologicalSort g = none

theorem q041 (g : Graph) : ¬ (False ∨ ¬ (q040 g)) := sorry

def q042 : Prop :=
  topologicalSort [] = some []

theorem q043 : ¬ (False ∨ ¬ (q042)) := sorry

def q044 : Prop :=
  topologicalSort [[1], [0]] = none

theorem q045 : ¬ (False ∨ ¬ (q044)) := sorry

def q046 : Prop :=
  topologicalSort [[2]] = none

theorem q047 : ¬ (False ∨ ¬ (q046)) := sorry

def q048 (g : Graph) : Prop :=
  q015 g ∧
  q017 g ∧
  q019 g ∧
  q021 g ∧
  q023 g ∧
  q026 g ∧
  q028 g ∧
  q030 g ∧
  q032 g ∧
  q034 g ∧
  q036 g ∧
  q038 g ∧
  q040 g ∧
  q042 ∧
  q044 ∧
  q046

theorem q049 (g : Graph) (_hPre : q010 g) : ¬ (False ∨ ¬ (q048 g)) := sorry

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
    (init : Option (List Nat)) : ¬ (False ∨ ¬ ((Id.run do
      let mut found := init
      for order in candidates do
        found := findTopoStep g found order
      return found) =
    List.foldl (findTopoStep g) init candidates)) := sorry

lemma q053
    (g : Graph) (candidates : List (List Nat))
    (init : Option (List Nat)) : ¬ (False ∨ ¬ (List.foldl (findTopoStep g) init candidates =
      match init with
      | some existing => some existing
      | none => findTopo g candidates)) := sorry

theorem q054 (g : Graph) : ¬ (False ∨ ¬ (topologicalSort g = topologicalSortImp g)) := sorry

end TopologicalSort
