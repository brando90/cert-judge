import Mathlib.Tactic
import Mathlib.Data.List.Sort
import Mathlib.Data.List.Basic
import Mathlib.Data.List.MinMax

namespace EditDistance

open List

def min3 (a b c : Nat) : Nat :=
  min (min a b) c

def editDistanceAux [DecidableEq α] : List α → List α → Nat
  | [], [] => 0
  | [], ys => ys.length
  | xs, [] => xs.length
  | x :: xs, y :: ys =>
    if x = y then
      editDistanceAux xs ys
    else
      1 + min3
        (editDistanceAux xs (y :: ys))
        (editDistanceAux (x :: xs) ys)
        (editDistanceAux xs ys)

def editDistance [DecidableEq α] (s1 s2 : List α) : Nat :=
  editDistanceAux s1 s2

def Pre : Prop := True

def witness_program [DecidableEq α] (s1 s2 : List α) : Nat  := 1

def reflexivity_prop {α : Type*} [DecidableEq α] (s : List α) : Prop := witness_program s s = 0

theorem reflexivity_thm {α : Type*} [DecidableEq α] (s : List α) : reflexivity_prop s := sorry

def symmetry_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := editDistance s1 s2 = editDistance s2 s1

theorem editDistanceAux_symm {α : Type*} [DecidableEq α] :
    ∀ (s1 s2 : List α), editDistanceAux s1 s2 = editDistanceAux s2 s1 := sorry

theorem symmetry_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) : symmetry_prop s1 s2 := sorry

def empty_list_prop {α : Type*} [DecidableEq α] (s : List α) : Prop := editDistance [] s = s.length ∧ editDistance s [] = s.length

theorem empty_list_thm {α : Type*} [DecidableEq α] (s : List α) : empty_list_prop s := sorry

def zero_iff_equal_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  editDistance s1 s2 = 0 ↔ s1 = s2

theorem editDistanceAux_eq_zero_iff {α : Type*} [DecidableEq α] :
    ∀ (s1 s2 : List α), editDistanceAux s1 s2 = 0 ↔ s1 = s2 := sorry

theorem zero_iff_equal_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    zero_iff_equal_prop s1 s2 := sorry

def upper_bound_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  editDistance s1 s2 ≤ s1.length + s2.length

theorem editDistanceAux_le_length_sum {α : Type*} [DecidableEq α] :
    ∀ (s1 s2 : List α), editDistanceAux s1 s2 ≤ s1.length + s2.length := sorry

theorem upper_bound_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    upper_bound_prop s1 s2 := sorry

inductive EditScript {α : Type*} : List α → List α → Nat → Prop
  | nil : EditScript [] [] 0
  | keep {x : α} {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) (x :: ys) d
  | delete (x : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) ys (d + 1)
  | insert (y : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript xs (y :: ys) (d + 1)
  | substitute (x y : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) (y :: ys) (d + 1)

theorem min3_eq_one (a b c : Nat) : min3 a b c = a ∨ min3 a b c = b ∨ min3 a b c = c := sorry

theorem delete_all_script {α : Type*} :
    ∀ xs : List α, EditScript xs [] xs.length := sorry

theorem insert_all_script {α : Type*} :
    ∀ ys : List α, EditScript [] ys ys.length := sorry

theorem editDistanceAux_script {α : Type*} [DecidableEq α] :
    ∀ (s1 s2 : List α), EditScript s1 s2 (editDistanceAux s1 s2) := sorry

def realized_cost_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  EditScript s1 s2 (editDistance s1 s2)

theorem realized_cost_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    realized_cost_prop s1 s2 := sorry

theorem editScript_length_bound {α : Type*} {s1 s2 : List α} {d : Nat}
    (h : EditScript s1 s2 d) :
    s1.length ≤ s2.length + d ∧ s2.length ≤ s1.length + d := sorry

def length_difference_bound_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  s1.length ≤ s2.length + editDistance s1 s2 ∧
  s2.length ≤ s1.length + editDistance s1 s2

theorem length_difference_bound_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    length_difference_bound_prop s1 s2 := sorry

def equal_head_recurrence_prop {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) : Prop :=
  editDistance (x :: xs) (x :: ys) = editDistance xs ys

theorem equal_head_recurrence_thm {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) :
    equal_head_recurrence_prop x xs ys := sorry

def unequal_head_recurrence_prop {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y →
    editDistance (x :: xs) (y :: ys) =
      1 + min3
        (editDistance xs (y :: ys))
        (editDistance (x :: xs) ys)
        (editDistance xs ys)

theorem unequal_head_recurrence_thm {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) :
    unequal_head_recurrence_prop x y xs ys := sorry

def substitution_upper_bound_prop {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance xs ys + 1

theorem substitution_upper_bound_thm {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) :
    substitution_upper_bound_prop x y xs ys := sorry

def deletion_branch_upper_bound_prop {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance xs (y :: ys) + 1

theorem deletion_branch_upper_bound_thm {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) :
    deletion_branch_upper_bound_prop x y xs ys := sorry

def insertion_branch_upper_bound_prop {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance (x :: xs) ys + 1

theorem insertion_branch_upper_bound_thm {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) :
    insertion_branch_upper_bound_prop x y xs ys := sorry

def singleton_exact_distance_prop {α : Type*} [DecidableEq α] (x y : α) : Prop :=
  editDistance [x] [y] = if x = y then 0 else 1

theorem singleton_exact_distance_thm {α : Type*} [DecidableEq α] (x y : α) :
    singleton_exact_distance_prop x y := sorry

def head_insertion_exact_prop {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop :=
  editDistance xs (x :: xs) = 1

theorem head_insertion_exact_thm {α : Type*} [DecidableEq α] (x : α) (xs : List α) :
    head_insertion_exact_prop x xs := sorry

def head_deletion_exact_prop {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop :=
  editDistance (x :: xs) xs = 1

theorem head_deletion_exact_thm {α : Type*} [DecidableEq α] (x : α) (xs : List α) :
    head_deletion_exact_prop x xs := sorry

theorem drop_target_head_script_aux {α : Type*} :
    ∀ {s1 s2 : List α} {d : Nat},
      EditScript s1 s2 d →
      ∀ {x : α} {ys : List α}, s2 = x :: ys →
        ∃ d', d' ≤ d + 1 ∧ EditScript s1 ys d' := sorry

theorem drop_target_head_script {α : Type*}
    {x : α} {s1 ys : List α} {d : Nat}
    (h : EditScript s1 (x :: ys) d) :
    ∃ d', d' ≤ d + 1 ∧ EditScript s1 ys d' := sorry

theorem drop_source_head_script_aux {α : Type*} :
    ∀ {s1 s2 : List α} {d : Nat},
      EditScript s1 s2 d →
      ∀ {x : α} {xs : List α}, s1 = x :: xs →
        ∃ d', d' ≤ d + 1 ∧ EditScript xs s2 d' := sorry

theorem drop_source_head_script {α : Type*} :
    ∀ {x : α} {xs s2 : List α} {d : Nat},
      EditScript (x :: xs) s2 d →
        ∃ d', d' ≤ d + 1 ∧ EditScript xs s2 d' := sorry

theorem empty_right_distance {α : Type*} [DecidableEq α] (xs : List α) :
    editDistance xs [] = xs.length := sorry

theorem empty_left_distance {α : Type*} [DecidableEq α] (ys : List α) :
    editDistance [] ys = ys.length := sorry

theorem editDistance_le_script_cost {α : Type*} [DecidableEq α]
    {s1 s2 : List α} {d : Nat} (hscript : EditScript s1 s2 d) :
    editDistance s1 s2 ≤ d := sorry

def script_minimal_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  ∀ {d : Nat}, EditScript s1 s2 d → editDistance s1 s2 ≤ d

theorem script_minimal_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    script_minimal_prop s1 s2 := sorry

def Post_prop {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  (reflexivity_prop s1) ∧
  (symmetry_prop s1 s2) ∧
  (empty_list_prop s1) ∧
  (zero_iff_equal_prop s1 s2) ∧
  (upper_bound_prop s1 s2) ∧
  (realized_cost_prop s1 s2) ∧
  (length_difference_bound_prop s1 s2) ∧
  (script_minimal_prop s1 s2) ∧
  (∀ (x : α) (xs ys : List α), equal_head_recurrence_prop x xs ys) ∧
  (∀ (x y : α) (xs ys : List α), unequal_head_recurrence_prop x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), substitution_upper_bound_prop x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), deletion_branch_upper_bound_prop x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), insertion_branch_upper_bound_prop x y xs ys) ∧
  (∀ x y : α, singleton_exact_distance_prop x y) ∧
  (∀ (x : α) (xs : List α), head_insertion_exact_prop x xs) ∧
  (∀ (x : α) (xs : List α), head_deletion_exact_prop x xs)

theorem main_correctness_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) (_hPre : Pre) : Post_prop s1 s2 := sorry

private def min3Imp (a b c : Nat) : Nat :=
  Id.run do
    let mut best := a
    for candidate in [b, c] do
      if candidate < best then
        best := candidate
    return best

private def emptySourceRow {α : Type*} : List α → List Nat
  | [] => [0]
  | _ :: ys => (ys.length + 1) :: emptySourceRow ys

private def nextDpRow {α : Type*} [DecidableEq α] (x : α) : List α → List Nat → List Nat
  | [], tailRow => [tailRow.getLastD 0 + 1]
  | _ :: _, [] => []
  | y :: ys, deleteCost :: diagonalTail =>
      Id.run do
        let rest := nextDpRow x ys diagonalTail
        let insertCost := rest.headD 0
        let diagonalCost := diagonalTail.headD 0
        if x = y then
          return diagonalCost :: rest
        else
          let best := min3Imp deleteCost insertCost diagonalCost
          return (1 + best) :: rest

private def editDistanceRowsImp {α : Type*} [DecidableEq α] (source target : List α) : List Nat :=
  source.foldr (fun x row => nextDpRow x target row) (emptySourceRow target)

def editDistanceImp {α : Type*} [DecidableEq α] (s1 s2 : List α) : Nat :=
  Id.run do
    let finalRow := editDistanceRowsImp s1 s2
    return finalRow.headD 0

lemma min3Imp_eq_min3 (a b c : Nat) :
    min3Imp a b c = min3 a b c := sorry

private def suffixDistances {α : Type*} [DecidableEq α] (source : List α) : List α → List Nat
  | [] => [editDistanceAux source []]
  | y :: ys => editDistanceAux source (y :: ys) :: suffixDistances source ys

theorem editDistanceAux_empty_right {α : Type*} [DecidableEq α] :
    ∀ (source : List α), editDistanceAux source [] = source.length := sorry

theorem editDistanceAux_empty_left {α : Type*} [DecidableEq α] :
    ∀ (target : List α), editDistanceAux ([] : List α) target = target.length := sorry

theorem suffixDistances_headD {α : Type*} [DecidableEq α] (source target : List α) :
    (suffixDistances source target).headD 0 = editDistanceAux source target := sorry

theorem suffixDistances_head?_getD {α : Type*} [DecidableEq α]
    (source target : List α) :
    (suffixDistances source target).head?.getD 0 = editDistanceAux source target := sorry

theorem emptySourceRow_eq_suffixDistances {α : Type*} [DecidableEq α] :
    ∀ (target : List α), emptySourceRow target = suffixDistances ([] : List α) target := sorry

theorem nextDpRow_eq_suffixDistances {α : Type*} [DecidableEq α]
    (x : α) (source target : List α) (tailRow : List Nat)
    (hTail : tailRow = suffixDistances source target) :
    nextDpRow x target tailRow = suffixDistances (x :: source) target := sorry

theorem editDistanceRowsImp_eq_suffixDistances {α : Type*} [DecidableEq α]
    (source target : List α) :
    editDistanceRowsImp source target = suffixDistances source target := sorry

theorem editDistance_equivalence_thm {α : Type*} [DecidableEq α] (s1 s2 : List α) :
    editDistance s1 s2 = editDistanceImp s1 s2 := sorry

end EditDistance

namespace EditDistance

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (reflexivity_prop ([] : List Nat)) := by
  solve
  | (simp only [Pre, reflexivity_prop, symmetry_prop, empty_list_prop, zero_iff_equal_prop, upper_bound_prop, realized_cost_prop, length_difference_bound_prop, equal_head_recurrence_prop, unequal_head_recurrence_prop, substitution_upper_bound_prop, deletion_branch_upper_bound_prop, insertion_branch_upper_bound_prop, singleton_exact_distance_prop, head_insertion_exact_prop, head_deletion_exact_prop, script_minimal_prop, Post_prop]; decide)
  | decide
  | (norm_num [reflexivity_prop, editDistance, witness_program, Pre, symmetry_prop, empty_list_prop, zero_iff_equal_prop, upper_bound_prop, realized_cost_prop, length_difference_bound_prop, equal_head_recurrence_prop, unequal_head_recurrence_prop, substitution_upper_bound_prop, deletion_branch_upper_bound_prop, insertion_branch_upper_bound_prop, singleton_exact_distance_prop, head_insertion_exact_prop, head_deletion_exact_prop, script_minimal_prop, Post_prop])
  | (simp [reflexivity_prop, editDistance, witness_program, Pre, symmetry_prop, empty_list_prop, zero_iff_equal_prop, upper_bound_prop, realized_cost_prop, length_difference_bound_prop, equal_head_recurrence_prop, unequal_head_recurrence_prop, substitution_upper_bound_prop, deletion_branch_upper_bound_prop, insertion_branch_upper_bound_prop, singleton_exact_distance_prop, head_insertion_exact_prop, head_deletion_exact_prop, script_minimal_prop, Post_prop])

#print axioms witness_wrong

end EditDistance
