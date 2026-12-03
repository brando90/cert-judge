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

theorem q007 (xs : List Nat) : True := sorry

theorem q008 (h : Heap) : True := sorry

theorem q009 (xs : List Nat) : True := sorry

def q010 (x : Nat) (h : Heap) : Prop := True

theorem q011 (x : Nat) (h : Heap) : True := sorry

def q012 (x : Nat) (h : Heap) : Prop := True

theorem q013 (x : Nat) (h : Heap) : True := sorry

def q014 (xs : List Nat) : Prop := True

theorem q015 (xs : List Nat) : True := sorry

def q016 (xs : List Nat) : Prop := True

theorem q017 (xs : List Nat) : True := sorry

theorem q018 {x : Nat} {xs : List Nat}
    (h : List.Pairwise (· ≤ ·) (x :: xs)) : True := sorry

def q019 (x : Nat) (h : Heap) : Prop := True

theorem q020 (x : Nat) (h : Heap) : True := sorry

def q021 (x : Nat) (h : Heap) : Prop := True

theorem q022 (x : Nat) (h : Heap) : True := sorry

def q023 (xs : List Nat) : Prop := True

theorem q024 (xs : List Nat) : True := sorry

def q025 (xs : List Nat) : Prop := True

theorem q026 (xs : List Nat) : True := sorry

def q027 (xs : List Nat) : Prop := True

theorem q028 (xs : List Nat) : True := sorry

def q029 (xs : List Nat) : Prop := True

theorem q030 (xs : List Nat) : True := sorry

def q031 (xs : List Nat) : Prop := True

theorem q032 (xs : List Nat) : True := sorry

def q033 (xs : List Nat) : Prop := True

theorem q034 (xs : List Nat) (_hPre : q006) : True := sorry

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

lemma q037 (l : List Nat) (init : Heap) : True := sorry

theorem q038 (xs : List Nat) : True := sorry

theorem q039 (xs : List Nat) : True := sorry

end HeapSort
