import Mathlib
import veribench.cs_set.heapsort_max_heapify
import veribench.cs_set.heapsort_build_heap

namespace HeapsortAlgorithm

open List

def parent (i : Nat) : Nat := (i - 1) / 2

def left (i : Nat) : Nat := 2 * i + 1

def right (i : Nat) : Nat := 2 * i + 2

def mySwap (arr : Array Nat) (i j : Nat) : Array Nat :=
  let vi := arr[i]!
  let vj := arr[j]!
  (arr.set! i vj).set! j vi

def maxHeapify (arr : Array Nat) (i : Nat) (heapSize : Nat) (fuel : Nat) : Array Nat :=
  MaxHeapify.maxHeapify arr heapSize i fuel

theorem q005
    (arr : Array Nat) (heapSize i : Nat) : True := sorry

def buildMaxHeap (arr : Array Nat) : Array Nat :=
  let n := arr.size
  if n <= 1 then arr
  else
    let start := parent (n - 1)
    let rec loop (arr : Array Nat) (fuel : Nat) (i : Nat) : Array Nat :=
      match fuel with
      | 0 => arr
      | fuel' + 1 =>
        let arr' := maxHeapify arr i n n
        if i == 0 then arr'
        else loop arr' fuel' (i - 1)
    loop arr (start + 1) start

def heapsort (arr : Array Nat) : Array Nat :=
  if arr.size <= 1 then arr
  else
    let heap := buildMaxHeap arr
    let rec extractLoop (arr : Array Nat) (i : Nat) (fuel : Nat) : Array Nat :=
      match fuel with
      | 0 => arr
      | fuel' + 1 =>
        if i == 0 then arr
        else
          let arr' := mySwap arr 0 i
          let arr'' := maxHeapify arr' 0 i i
          extractLoop arr'' (i - 1) fuel'
    extractLoop heap (arr.size - 1) arr.size

def q008 : Prop := True

theorem q009 (arr : Array Nat) (i j : Nat) : True := sorry

theorem q010 (arr : Array Nat) (i heapSize fuel : Nat) : True := sorry

theorem q011
    (arr : Array Nat) (heapSize i fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) : True := sorry

theorem q012
    (arr : Array Nat) (i heapSize fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) : True := sorry

theorem q013 (n : Nat) (a : Array Nat) (fuel i : Nat) : True := sorry

theorem q014 (arr : Array Nat) : True := sorry

theorem q015 (arr : Array Nat) (i fuel : Nat) (h : arr.size = n) : True := sorry

theorem q016 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) : True := sorry

theorem q017 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hji : j ≠ i) : True := sorry

theorem q018 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) : True := sorry

theorem q019 (arr : Array Nat) {i j k : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hk : k < arr.size)
    (hki : k ≠ i) (hkj : k ≠ j) : True := sorry

theorem q020 (arr : Array Nat) (i heapSize fuel : Nat)
    (_hheap : heapSize ≤ arr.size) (_hi : i < arr.size) : True := sorry

theorem q021 (n : Nat) (a : Array Nat) (fuel i : Nat)
    (hn : n ≤ a.size) (hi : i < a.size) : True := sorry

theorem q022 (arr : Array Nat) : True := sorry

theorem q023 (arr : Array Nat) (i fuel : Nat)
    (hi : i < arr.size) : True := sorry

theorem q024 (arr : Array Nat) : True := sorry

theorem q025
    (n : Nat) (arr : Array Nat) (fuel i : Nat)
    (hn : n ≤ arr.size) (hi : i < n) (hfuel : fuel = i + 1)
    (hSuffix : BuildMaxHeap.allSubtreesHeap arr n (i + 1)) : True := sorry

theorem q026 (arr : Array Nat) : True := sorry

theorem q027 (k : Nat) (hk : k ≠ 0) : True := sorry

theorem q028 (k : Nat) (hk : k ≠ 0) : True := sorry

theorem q029 {root mid desc : Nat}
    (hmid : MaxHeapify.InSubtree root mid)
    (hdesc : MaxHeapify.InSubtree mid desc) : True := sorry

theorem q030 (k : Nat) : True := sorry

theorem q031
    (arr : Array Nat) (heapSize : Nat)
    (hSize : heapSize ≤ arr.size)
    (hHeap : ∀ root : Nat, root < heapSize →
      MaxHeapify.isMaxHeapAtSubtree arr heapSize root) : True := sorry

theorem q032
    (arr : Array Nat) (heapSize boundary root : Nat)
    (hboundary : boundary < arr.size)
    (hheapSize : heapSize ≤ boundary)
    (hrootPos : root ≠ 0)
    (hrootBoundary : root < boundary)
    (hheap : MaxHeapify.isMaxHeapAtSubtree arr (boundary + 1) root) : True := sorry

def q033 (arr : Array Nat) : Prop := True

def q034 (a b : Array Nat) : Prop := True

def q035 (arr : Array Nat) (heapSize : Nat) : Prop := True

def q036 (arr : Array Nat) (i : Nat) : Prop := True

def q037 (arr : Array Nat) (i : Nat) : Prop := True

def q038 (arr : Array Nat) (i : Nat) : Prop := True

theorem q039
    (arr : Array Nat) (heapSize bound : Nat)
    (hHeapPos : 0 < heapSize)
    (hHeapSize : heapSize ≤ arr.size)
    (hBound : ∀ k : Nat, k < heapSize → arr[k]! ≤ bound) : True := sorry

theorem q040
    (arr : Array Nat) (hInv : q038 arr 0) : True := sorry

set_option maxHeartbeats 800000 in
theorem q041
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hiPos : i ≠ 0)
    (hInv : q038 arr i) : True := sorry

theorem q042
    (arr : Array Nat) (hpos : 0 < arr.size) : True := sorry

set_option maxHeartbeats 800000 in
theorem q043
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hInv : q038 arr i) : True := sorry

def q044 (arr : Array Nat) : Prop := True

theorem q045 (arr : Array Nat) : True := sorry

def q046 (arr : Array Nat) : Prop := True

theorem q047 (arr : Array Nat) : True := sorry

def q048 (arr : Array Nat) : Prop := True

theorem q049 (arr : Array Nat) : True := sorry

def q050 (arr : Array Nat) (i : Nat) : Prop := True

theorem q051 (arr : Array Nat) (i : Nat) : True := sorry

def q052 (arr : Array Nat) (i : Nat) : Prop := True

theorem q053 (arr : Array Nat) (i : Nat) : True := sorry

def q054 (arr : Array Nat) (i : Nat) : Prop := True

theorem q055 (arr : Array Nat) (i : Nat) : True := sorry

def q056 (arr : Array Nat) (i heapSize : Nat) : Prop := True

theorem q057 (arr : Array Nat) (i heapSize : Nat) : True := sorry

def q058 (arr : Array Nat) (i : Nat) : Prop := True

theorem q059 (arr : Array Nat) (i : Nat) : True := sorry

def q060 (x : Nat) : Prop := True

theorem q061 (x : Nat) : True := sorry

def q062 : Prop := True

theorem q063 : True := sorry

def q064 (a b : Nat) : Prop := True

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q065 (a b : Nat) : True := sorry

def q066 (a b c : Nat) : Prop := True

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q067 (a b c : Nat) : True := sorry

def q068 (a b c d : Nat) : Prop := True

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem q069 (a b c d : Nat) : True := sorry

def q070 (a b c : Nat) : Prop := True

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q071 (a b c : Nat) : True := sorry

def q072 (a b c : Nat) : Prop := True

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem q073 (a b c : Nat) : True := sorry

def q074 (arr : Array Nat) : Prop := True

theorem q075 (arr : Array Nat) (_hPre : q008) : True := sorry

private def repeatState {σ : Type} : Nat → (σ → σ) → σ → σ
  | 0, _step, st => st
  | fuel + 1, step, st => repeatState fuel step (step st)

private def buildMaxHeapImpStep (n : Nat)
    (st : Array Nat × Nat × Bool) : Array Nat × Nat × Bool :=
  let arr := st.1
  let i := st.2.1
  let stopped := st.2.2
  if stopped then
    st
  else
    let arr' := maxHeapify arr i n n
    if i == 0 then
      (arr', i, true)
    else
      (arr', i - 1, false)

private def buildMaxHeapImpLoop (n : Nat) (arr : Array Nat) (fuel i : Nat) : Array Nat :=
  (repeatState fuel (buildMaxHeapImpStep n) (arr, i, false)).1

private def buildMaxHeapImp (arr : Array Nat) : Array Nat :=
  Id.run do
    let n := arr.size
    if n <= 1 then
      return arr
    else
      let start := parent (n - 1)
      return buildMaxHeapImpLoop n arr (start + 1) start

private def extractLoopImpStep
    (st : Array Nat × Nat × Bool) : Array Nat × Nat × Bool :=
  let arr := st.1
  let i := st.2.1
  let stopped := st.2.2
  if stopped then
    st
  else if i == 0 then
    (arr, i, true)
  else
    let arr' := mySwap arr 0 i
    let arr'' := maxHeapify arr' 0 i i
    (arr'', i - 1, false)

private def extractLoopImp (arr : Array Nat) (i fuel : Nat) : Array Nat :=
  (repeatState fuel extractLoopImpStep (arr, i, false)).1

def heapsortImp (arr : Array Nat) : Array Nat :=
  Id.run do
    if arr.size <= 1 then
      return arr
    else
      let mut working := buildMaxHeapImp arr
      working := extractLoopImp working (arr.size - 1) arr.size
      return working

theorem q083 {α : Type} (c : Prop) [Decidable c] (a b : α) : True := sorry

theorem q084
    (n : Nat) (arr : Array Nat) (fuel i : Nat) : True := sorry

theorem q085
    (n : Nat) (arr : Array Nat) (fuel i : Nat) : True := sorry

theorem q086 (arr : Array Nat) : True := sorry

theorem q087
    (arr : Array Nat) (i fuel : Nat) : True := sorry

theorem q088
    (arr : Array Nat) (i fuel : Nat) : True := sorry

theorem q089 (arr : Array Nat) : True := sorry

end HeapsortAlgorithm
