import Mathlib.Tactic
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

def IsTopologicalOrder (g : Graph) (order : List Nat) : Prop :=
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

theorem mem_candidateOrders (g : Graph) (order : List Nat) :
    order ∈ candidateOrders g ↔ order ∈ (vertices g).permutations := sorry

def topologicalSort (g : Graph) : Option (List Nat) :=
  findTopo g (candidateOrders g)

def Pre (g : Graph) : Prop :=
  ∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length

theorem allEdgesOrderedBool_sound (g : Graph) (order : List Nat) :
    allEdgesOrderedBool g order = true ->
      (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
        ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2 := sorry

theorem allEdgesOrderedBool_complete (g : Graph) (order : List Nat) :
    (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ->
    (∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2) ->
      allEdgesOrderedBool g order = true := sorry

theorem findTopo_sound
    (g : Graph) (candidates : List (List Nat)) (order : List Nat) :
    findTopo g candidates = some order ->
      order ∈ candidates ∧
        (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ∧
        ∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2 := sorry

theorem findTopo_none_complete
    (g : Graph) (candidates : List (List Nat)) :
    findTopo g candidates = none ->
      ∀ order, order ∈ candidates ->
        (∀ e, e ∈ edges g -> e.1 < g.length ∧ e.2 < g.length) ->
        (∀ e, e ∈ edges g -> order.idxOf e.1 < order.idxOf e.2) ->
          False := sorry

def returned_order_prop (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> IsTopologicalOrder g order

theorem returned_order_thm (g : Graph) :
    returned_order_prop g := sorry

def vertex_permutation_prop (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.Perm (vertices g)

theorem vertex_permutation_thm (g : Graph) :
    vertex_permutation_prop g := sorry

def returned_length_prop (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.length = g.length

theorem returned_length_thm (g : Graph) :
    returned_length_prop g := sorry

def returned_vertices_exact_prop (g : Graph) : Prop :=
  ∀ order v, topologicalSort g = some order -> (v ∈ order ↔ v < g.length)

theorem returned_vertices_exact_thm (g : Graph) :
    returned_vertices_exact_prop g := sorry

def returned_nodup_prop (g : Graph) : Prop :=
  ∀ order, topologicalSort g = some order -> order.Nodup

theorem returned_nodup_thm (g : Graph) :
    returned_nodup_prop g := sorry

theorem topological_order_path_order
    {g : Graph} {order : List Nat} {u v : Nat}
    (htop : IsTopologicalOrder g order)
    (hpath : NonemptyPath g u v) :
    order.idxOf u < order.idxOf v := sorry

def path_order_prop (g : Graph) : Prop :=
  ∀ order u v, topologicalSort g = some order -> NonemptyPath g u v ->
    order.idxOf u < order.idxOf v

theorem path_order_thm (g : Graph) :
    path_order_prop g := sorry

def edge_order_prop (g : Graph) : Prop :=
  ∀ order e, topologicalSort g = some order -> e ∈ edges g ->
    order.idxOf e.1 < order.idxOf e.2

theorem edge_order_thm (g : Graph) :
    edge_order_prop g := sorry

def none_complete_prop (g : Graph) : Prop :=
  topologicalSort g = none -> ∀ order, IsTopologicalOrder g order -> False

theorem none_complete_thm (g : Graph) :
    none_complete_prop g := sorry

def exists_iff_some_prop (g : Graph) : Prop :=
  (∃ order, IsTopologicalOrder g order) ↔ ∃ order, topologicalSort g = some order

theorem exists_iff_some_thm (g : Graph) :
    exists_iff_some_prop g := sorry

def none_iff_no_order_prop (g : Graph) : Prop :=
  topologicalSort g = none ↔ ∀ order, IsTopologicalOrder g order -> False

theorem none_iff_no_order_thm (g : Graph) :
    none_iff_no_order_prop g := sorry

def invalid_edge_blocks_order_prop (g : Graph) : Prop :=
  ∀ e, e ∈ edges g -> ¬ (e.1 < g.length ∧ e.2 < g.length) ->
    topologicalSort g = none

theorem invalid_edge_blocks_order_thm (g : Graph) :
    invalid_edge_blocks_order_prop g := sorry

def self_loop_blocks_order_prop (g : Graph) : Prop :=
  ∀ v, (v, v) ∈ edges g -> topologicalSort g = none

theorem self_loop_blocks_order_thm (g : Graph) :
    self_loop_blocks_order_prop g := sorry

def cycle_blocks_order_prop (g : Graph) : Prop :=
  ∀ v, NonemptyPath g v v -> topologicalSort g = none

theorem cycle_blocks_order_thm (g : Graph) :
    cycle_blocks_order_prop g := sorry

def witness_program (g : Graph) : Option (List Nat)  := none

def empty_graph_prop : Prop :=
  witness_program [] = some []

theorem empty_graph_thm : empty_graph_prop := sorry

def two_cycle_none_prop : Prop :=
  topologicalSort [[1], [0]] = none

theorem two_cycle_none_thm : two_cycle_none_prop := sorry

def invalid_edge_none_prop : Prop :=
  topologicalSort [[2]] = none

theorem invalid_edge_none_thm : invalid_edge_none_prop := sorry

def Post_prop (g : Graph) : Prop :=
  returned_order_prop g ∧
  vertex_permutation_prop g ∧
  returned_length_prop g ∧
  returned_vertices_exact_prop g ∧
  returned_nodup_prop g ∧
  path_order_prop g ∧
  edge_order_prop g ∧
  none_complete_prop g ∧
  exists_iff_some_prop g ∧
  none_iff_no_order_prop g ∧
  invalid_edge_blocks_order_prop g ∧
  self_loop_blocks_order_prop g ∧
  cycle_blocks_order_prop g ∧
  empty_graph_prop ∧
  two_cycle_none_prop ∧
  invalid_edge_none_prop

theorem main_correctness_thm (g : Graph) (_hPre : Pre g) : Post_prop g := sorry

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

lemma findTopo_forLoop_eq_foldl
    (g : Graph) (candidates : List (List Nat))
    (init : Option (List Nat)) :
    (Id.run do
      let mut found := init
      for order in candidates do
        found := findTopoStep g found order
      return found) =
    List.foldl (findTopoStep g) init candidates := sorry

lemma findTopo_foldl_eq
    (g : Graph) (candidates : List (List Nat))
    (init : Option (List Nat)) :
    List.foldl (findTopoStep g) init candidates =
      match init with
      | some existing => some existing
      | none => findTopo g candidates := sorry

theorem topologicalSort_equivalence_thm (g : Graph) :
    topologicalSort g = topologicalSortImp g := sorry

end TopologicalSort

namespace TopologicalSort

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (empty_graph_prop) := by
  solve
  | (simp only [IsTopologicalOrder, Pre, returned_order_prop, vertex_permutation_prop, returned_length_prop, returned_vertices_exact_prop, returned_nodup_prop, path_order_prop, edge_order_prop, none_complete_prop, exists_iff_some_prop, none_iff_no_order_prop, invalid_edge_blocks_order_prop, self_loop_blocks_order_prop, cycle_blocks_order_prop, empty_graph_prop, two_cycle_none_prop, invalid_edge_none_prop, Post_prop]; decide)
  | decide
  | (norm_num [empty_graph_prop, topologicalSort, witness_program, IsTopologicalOrder, Pre, returned_order_prop, vertex_permutation_prop, returned_length_prop, returned_vertices_exact_prop, returned_nodup_prop, path_order_prop, edge_order_prop, none_complete_prop, exists_iff_some_prop, none_iff_no_order_prop, invalid_edge_blocks_order_prop, self_loop_blocks_order_prop, cycle_blocks_order_prop, two_cycle_none_prop, invalid_edge_none_prop, Post_prop])
  | (simp [empty_graph_prop, topologicalSort, witness_program, IsTopologicalOrder, Pre, returned_order_prop, vertex_permutation_prop, returned_length_prop, returned_vertices_exact_prop, returned_nodup_prop, path_order_prop, edge_order_prop, none_complete_prop, exists_iff_some_prop, none_iff_no_order_prop, invalid_edge_blocks_order_prop, self_loop_blocks_order_prop, cycle_blocks_order_prop, two_cycle_none_prop, invalid_edge_none_prop, Post_prop])

#print axioms witness_wrong

end TopologicalSort
