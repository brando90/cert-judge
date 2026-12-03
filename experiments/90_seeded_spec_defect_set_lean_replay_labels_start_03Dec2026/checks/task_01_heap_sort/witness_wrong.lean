import Mathlib.Tactic
import Mathlib.Data.List.Sort
import Mathlib.Data.List.Permutation

set_option linter.style.nativeDecide false

namespace HeapSort

open List

abbrev Heap := List Nat

def heapInsert (x : Nat) (h : Heap) : Heap :=
  List.orderedInsert (· ≤ ·) x h

def buildHeap (xs : List Nat) : Heap :=
  List.foldr heapInsert [] xs

def extractMin : Heap → Option (Nat × Heap)
  | [] => none
  | x :: xs => some (x, xs)

def drainHeap : Heap → List Nat
  | [] => []
  | x :: xs => x :: drainHeap xs

def heapSort (xs : List Nat) : List Nat :=
  drainHeap (buildHeap xs)

def Pre : Prop := True

theorem buildHeap_eq_builtin (xs : List Nat) :
    buildHeap xs = List.insertionSort (· ≤ ·) xs := sorry

theorem drainHeap_eq (h : Heap) : drainHeap h = h := sorry

theorem heapSort_eq_builtin (xs : List Nat) :
    heapSort xs = List.insertionSort (· ≤ ·) xs := sorry

def heap_insert_sorted_prop (x : Nat) (h : Heap) : Prop :=
  List.Pairwise (· ≤ ·) h → List.Pairwise (· ≤ ·) (heapInsert x h)

theorem heap_insert_sorted_thm (x : Nat) (h : Heap) :
    heap_insert_sorted_prop x h := sorry

def heap_insert_permutation_prop (x : Nat) (h : Heap) : Prop :=
  List.Perm (heapInsert x h) (x :: h)

theorem heap_insert_permutation_thm (x : Nat) (h : Heap) :
    heap_insert_permutation_prop x h := sorry

def build_heap_sorted_prop (xs : List Nat) : Prop :=
  List.Pairwise (· ≤ ·) (buildHeap xs)

theorem build_heap_sorted_thm (xs : List Nat) :
    build_heap_sorted_prop xs := sorry

def build_heap_permutation_prop (xs : List Nat) : Prop :=
  List.Perm (buildHeap xs) xs

theorem build_heap_permutation_thm (xs : List Nat) :
    build_heap_permutation_prop xs := sorry

theorem pairwise_head_le_all {x : Nat} {xs : List Nat}
    (h : List.Pairwise (· ≤ ·) (x :: xs)) :
    ∀ y, y ∈ xs → x ≤ y := sorry

def extract_min_front_prop (x : Nat) (h : Heap) : Prop :=
  extractMin (x :: h) = some (x, h)

theorem extract_min_front_thm (x : Nat) (h : Heap) :
    extract_min_front_prop x h := sorry

def extract_min_minimum_prop (x : Nat) (h : Heap) : Prop :=
  List.Pairwise (· ≤ ·) (x :: h) →
    extractMin (x :: h) = some (x, h) ∧ ∀ y, y ∈ h → x ≤ y

theorem extract_min_minimum_thm (x : Nat) (h : Heap) :
    extract_min_minimum_prop x h := sorry

def sorted_prop (xs : List Nat) : Prop :=
  List.Pairwise (· ≤ ·) (heapSort xs)

theorem sorted_thm (xs : List Nat) : sorted_prop xs := sorry

def witness_program (xs : List Nat) : List Nat  := []

def permutation_prop (xs : List Nat) : Prop :=
  List.Perm (witness_program xs) xs

theorem permutation_thm (xs : List Nat) : permutation_prop xs := sorry

def minimum_front_prop (xs : List Nat) : Prop :=
  match heapSort xs with
  | [] => True
  | h :: _ => ∀ y, y ∈ xs → h ≤ y

theorem minimum_front_thm (xs : List Nat) :
    minimum_front_prop xs := sorry

def membership_preservation_prop (xs : List Nat) : Prop :=
  ∀ y, y ∈ heapSort xs ↔ y ∈ xs

theorem membership_preservation_thm (xs : List Nat) :
    membership_preservation_prop xs := sorry

def idempotent_prop (xs : List Nat) : Prop :=
  heapSort (heapSort xs) = heapSort xs

theorem idempotent_thm (xs : List Nat) : idempotent_prop xs := sorry

def Post_prop (xs : List Nat) : Prop :=
  sorted_prop xs ∧
  permutation_prop xs ∧
  minimum_front_prop xs ∧
  membership_preservation_prop xs ∧
  idempotent_prop xs ∧
  (∀ x h, heap_insert_sorted_prop x h) ∧
  (∀ x h, heap_insert_permutation_prop x h) ∧
  build_heap_sorted_prop xs ∧
  build_heap_permutation_prop xs ∧
  (∀ x h, extract_min_front_prop x h) ∧
  (∀ x h, extract_min_minimum_prop x h)

theorem main_correctness_thm (xs : List Nat) (_hPre : Pre) : Post_prop xs := sorry

def buildHeapImp (xs : List Nat) : Heap :=
  Id.run do
    let mut h : Heap := []
    for x in xs.reverse do
      h := heapInsert x h
    return h

def heapSortImp (xs : List Nat) : List Nat :=
  Id.run do
    let h := buildHeapImp xs
    return drainHeap h

lemma forLoop_eq_foldl (l : List Nat) (init : Heap) :
    (Id.run do
      let mut h := init
      for x in l do
        h := heapInsert x h
      return h) =
    List.foldl (fun h x => heapInsert x h) init l := sorry

theorem buildHeap_equivalence_thm (xs : List Nat) :
    buildHeap xs = buildHeapImp xs := sorry

theorem heapSort_equivalence_thm (xs : List Nat) :
    heapSort xs = heapSortImp xs := sorry

end HeapSort

namespace HeapSort

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (permutation_prop [1]) := by
  solve
  | (simp only [Pre, heap_insert_sorted_prop, heap_insert_permutation_prop, build_heap_sorted_prop, build_heap_permutation_prop, extract_min_front_prop, extract_min_minimum_prop, sorted_prop, permutation_prop, minimum_front_prop, membership_preservation_prop, idempotent_prop, Post_prop]; decide)
  | decide
  | (norm_num [permutation_prop, heapSort, witness_program, Pre, heap_insert_sorted_prop, heap_insert_permutation_prop, build_heap_sorted_prop, build_heap_permutation_prop, extract_min_front_prop, extract_min_minimum_prop, sorted_prop, minimum_front_prop, membership_preservation_prop, idempotent_prop, Post_prop])
  | (simp [permutation_prop, heapSort, witness_program, Pre, heap_insert_sorted_prop, heap_insert_permutation_prop, build_heap_sorted_prop, build_heap_permutation_prop, extract_min_front_prop, extract_min_minimum_prop, sorted_prop, minimum_front_prop, membership_preservation_prop, idempotent_prop, Post_prop])

#print axioms witness_wrong

end HeapSort
