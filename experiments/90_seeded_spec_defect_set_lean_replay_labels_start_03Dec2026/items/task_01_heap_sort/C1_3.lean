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

def q006 : Prop := True

theorem q007 (xs : List Nat) : ¬ (False ∨ ¬ (buildHeap xs = List.insertionSort (· ≤ ·) xs)) := sorry

theorem q008 (h : Heap) : ¬ (False ∨ ¬ (drainHeap h = h)) := sorry

theorem q009 (xs : List Nat) : ¬ (False ∨ ¬ (heapSort xs = List.insertionSort (· ≤ ·) xs)) := sorry

def q010 (x : Nat) (h : Heap) : Prop :=
  List.Pairwise (· ≤ ·) h → List.Pairwise (· ≤ ·) (heapInsert x h)

theorem q011 (x : Nat) (h : Heap) : ¬ (False ∨ ¬ (q010 x h)) := sorry

def q012 (x : Nat) (h : Heap) : Prop :=
  List.Perm (heapInsert x h) (x :: h)

theorem q013 (x : Nat) (h : Heap) : ¬ (False ∨ ¬ (q012 x h)) := sorry

def q014 (xs : List Nat) : Prop :=
  List.Pairwise (· ≤ ·) (buildHeap xs)

theorem q015 (xs : List Nat) : ¬ (False ∨ ¬ (q014 xs)) := sorry

def q016 (xs : List Nat) : Prop :=
  List.Perm (buildHeap xs) xs

theorem q017 (xs : List Nat) : ¬ (False ∨ ¬ (q016 xs)) := sorry

theorem q018 {x : Nat} {xs : List Nat}
    (h : List.Pairwise (· ≤ ·) (x :: xs)) : ¬ (False ∨ ¬ (∀ y, y ∈ xs → x ≤ y)) := sorry

def q019 (x : Nat) (h : Heap) : Prop :=
  extractMin (x :: h) = some (x, h)

theorem q020 (x : Nat) (h : Heap) : ¬ (False ∨ ¬ (q019 x h)) := sorry

def q021 (x : Nat) (h : Heap) : Prop :=
  List.Pairwise (· ≤ ·) (x :: h) →
    extractMin (x :: h) = some (x, h) ∧ ∀ y, y ∈ h → x ≤ y

theorem q022 (x : Nat) (h : Heap) : ¬ (False ∨ ¬ (q021 x h)) := sorry

def q023 (xs : List Nat) : Prop :=
  List.Pairwise (· ≤ ·) (heapSort xs)

theorem q024 (xs : List Nat) : ¬ (False ∨ ¬ (q023 xs)) := sorry

def q025 (xs : List Nat) : Prop :=
  List.Perm (heapSort xs) xs

theorem q026 (xs : List Nat) : ¬ (False ∨ ¬ (q025 xs)) := sorry

def q027 (xs : List Nat) : Prop :=
  match heapSort xs with
  | [] => True
  | h :: _ => ∀ y, y ∈ xs → h ≤ y

theorem q028 (xs : List Nat) : ¬ (False ∨ ¬ (q027 xs)) := sorry

def q029 (xs : List Nat) : Prop :=
  ∀ y, y ∈ heapSort xs ↔ y ∈ xs

theorem q030 (xs : List Nat) : ¬ (False ∨ ¬ (q029 xs)) := sorry

def q031 (xs : List Nat) : Prop :=
  heapSort (heapSort xs) = heapSort xs

theorem q032 (xs : List Nat) : ¬ (False ∨ ¬ (q031 xs)) := sorry

def q033 (xs : List Nat) : Prop :=
  q023 xs ∧
  q025 xs ∧
  q027 xs ∧
  q029 xs ∧
  q031 xs ∧
  (∀ x h, q010 x h) ∧
  (∀ x h, q012 x h) ∧
  q014 xs ∧
  q016 xs ∧
  (∀ x h, q019 x h) ∧
  (∀ x h, q021 x h)

theorem q034 (xs : List Nat) (_hPre : q006) : ¬ (False ∨ ¬ (q033 xs)) := sorry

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

lemma q037 (l : List Nat) (init : Heap) : ¬ (False ∨ ¬ ((Id.run do
      let mut h := init
      for x in l do
        h := heapInsert x h
      return h) =
    List.foldl (fun h x => heapInsert x h) init l)) := sorry

theorem q038 (xs : List Nat) : ¬ (False ∨ ¬ (buildHeap xs = buildHeapImp xs)) := sorry

theorem q039 (xs : List Nat) : ¬ (False ∨ ¬ (heapSort xs = heapSortImp xs)) := sorry

end HeapSort
