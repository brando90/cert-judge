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
    (arr : Array Nat) (heapSize i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.maxHeapify arr heapSize i 0 = arr) := sorry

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

theorem q009 (arr : Array Nat) (i j : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((mySwap arr i j).size = arr.size) := sorry

theorem q010 (arr : Array Nat) (i heapSize fuel : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((maxHeapify arr i heapSize fuel).size = arr.size) := sorry

theorem q011
    (arr : Array Nat) (heapSize i fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((MaxHeapify.maxHeapify arr heapSize i fuel)[k]! = arr[k]!) := sorry

theorem q012
    (arr : Array Nat) (i heapSize fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((maxHeapify arr i heapSize fuel)[k]! = arr[k]!) := sorry

theorem q013 (n : Nat) (a : Array Nat) (fuel i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((buildMaxHeap.loop n a fuel i).size = a.size) := sorry

theorem q014 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((buildMaxHeap arr).size = arr.size) := sorry

theorem q015 (arr : Array Nat) (i fuel : Nat) (h : arr.size = n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((heapsort.extractLoop arr i fuel).size = n) := sorry

theorem q016 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((mySwap arr i j).toList.Perm arr.toList) := sorry

theorem q017 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hji : j ≠ i) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((mySwap arr i j)[i]! = arr[j]!) := sorry

theorem q018 (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((mySwap arr i j)[j]! = arr[i]!) := sorry

theorem q019 (arr : Array Nat) {i j k : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hk : k < arr.size)
    (hki : k ≠ i) (hkj : k ≠ j) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((mySwap arr i j)[k]! = arr[k]!) := sorry

theorem q020 (arr : Array Nat) (i heapSize fuel : Nat)
    (_hheap : heapSize ≤ arr.size) (_hi : i < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((maxHeapify arr i heapSize fuel).toList.Perm arr.toList) := sorry

theorem q021 (n : Nat) (a : Array Nat) (fuel i : Nat)
    (hn : n ≤ a.size) (hi : i < a.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((buildMaxHeap.loop n a fuel i).toList.Perm a.toList) := sorry

theorem q022 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((buildMaxHeap arr).toList.Perm arr.toList) := sorry

theorem q023 (arr : Array Nat) (i fuel : Nat)
    (hi : i < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((heapsort.extractLoop arr i fuel).toList.Perm arr.toList) := sorry

theorem q024 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((heapsort arr).toList.Perm arr.toList) := sorry

theorem q025
    (n : Nat) (arr : Array Nat) (fuel i : Nat)
    (hn : n ≤ arr.size) (hi : i < n) (hfuel : fuel = i + 1)
    (hSuffix : BuildMaxHeap.allSubtreesHeap arr n (i + 1)) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (BuildMaxHeap.allSubtreesHeap (buildMaxHeap.loop n arr fuel i) n 0) := sorry

theorem q026 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ root : Nat, root < arr.size →
      MaxHeapify.isMaxHeapAtSubtree (buildMaxHeap arr) arr.size root) := sorry

theorem q027 (k : Nat) (hk : k ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.parent k < k) := sorry

theorem q028 (k : Nat) (hk : k ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.InSubtree (MaxHeapify.parent k) k) := sorry

theorem q029 {root mid desc : Nat}
    (hmid : MaxHeapify.InSubtree root mid)
    (hdesc : MaxHeapify.InSubtree mid desc) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.InSubtree root desc) := sorry

theorem q030 (k : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.InSubtree 0 k) := sorry

theorem q031
    (arr : Array Nat) (heapSize : Nat)
    (hSize : heapSize ≤ arr.size)
    (hHeap : ∀ root : Nat, root < heapSize →
      MaxHeapify.isMaxHeapAtSubtree arr heapSize root) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ k : Nat, k < heapSize → arr[0]! ≥ arr[k]!) := sorry

theorem q032
    (arr : Array Nat) (heapSize boundary root : Nat)
    (hboundary : boundary < arr.size)
    (hheapSize : heapSize ≤ boundary)
    (hrootPos : root ≠ 0)
    (hrootBoundary : root < boundary)
    (hheap : MaxHeapify.isMaxHeapAtSubtree arr (boundary + 1) root) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (MaxHeapify.isMaxHeapAtSubtree (mySwap arr 0 boundary) heapSize root) := sorry

def q033 (arr : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ i j : Fin arr.size, i.val < j.val → arr[i] <= arr[j])

def q034 (a b : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a.toList ~ b.toList)

def q035 (arr : Array Nat) (heapSize : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ root : Nat, root < heapSize →
    MaxHeapify.isMaxHeapAtSubtree arr heapSize root)

def q036 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ p q : Nat, i < p → p < q → q < arr.size → arr[p]! ≤ arr[q]!)

def q037 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ p s : Nat, p ≤ i → i < s → s < arr.size → arr[p]! ≤ arr[s]!)

def q038 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q035 arr (i + 1) ∧ q036 arr i ∧ q037 arr i)

theorem q039
    (arr : Array Nat) (heapSize bound : Nat)
    (hHeapPos : 0 < heapSize)
    (hHeapSize : heapSize ≤ arr.size)
    (hBound : ∀ k : Nat, k < heapSize → arr[k]! ≤ bound) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((maxHeapify arr 0 heapSize heapSize)[0]! ≤ bound) := sorry

theorem q040
    (arr : Array Nat) (hInv : q038 arr 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q033 arr) := sorry

set_option maxHeartbeats 800000 in
theorem q041
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hiPos : i ≠ 0)
    (hInv : q038 arr i) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q038 (maxHeapify (mySwap arr 0 i) 0 i i) (i - 1)) := sorry

theorem q042
    (arr : Array Nat) (hpos : 0 < arr.size) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q038 (buildMaxHeap arr) (arr.size - 1)) := sorry

set_option maxHeartbeats 800000 in
theorem q043
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hInv : q038 arr i) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q033 (heapsort.extractLoop arr i (i + 1))) := sorry

def q044 (arr : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((heapsort arr).size = arr.size)

theorem q045 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q044 arr) := sorry

def q046 (arr : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q034 (heapsort arr) arr)

theorem q047 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q046 arr) := sorry

def q048 (arr : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q033 (heapsort arr))

theorem q049 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q048 arr) := sorry

def q050 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (0 < arr.size → i < arr.size → (mySwap arr 0 i)[i]! = arr[0]!)

theorem q051 (arr : Array Nat) (i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q050 arr i) := sorry

def q052 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (0 < arr.size → i < arr.size → i ≠ 0 → (mySwap arr 0 i)[0]! = arr[i]!)

theorem q053 (arr : Array Nat) (i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q052 arr i) := sorry

def q054 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (0 < arr.size →
  i < arr.size →
  (∀ k : Nat, k ≤ i → arr[0]! ≥ arr[k]!) →
  ∀ k : Nat, k < i → (mySwap arr 0 i)[i]! ≥ (mySwap arr 0 i)[k]!)

theorem q055 (arr : Array Nat) (i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q054 arr i) := sorry

def q056 (arr : Array Nat) (i heapSize : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (maxHeapify arr i heapSize 0 = arr)

theorem q057 (arr : Array Nat) (i heapSize : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q056 arr i heapSize) := sorry

def q058 (arr : Array Nat) (i : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (heapsort.extractLoop arr i 0 = arr)

theorem q059 (arr : Array Nat) (i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q058 arr i) := sorry

def q060 (x : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (heapsort #[x] = #[x])

theorem q061 (x : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q060 x) := sorry

def q062 : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (heapsort #[] = #[])

theorem q063 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q062) := sorry

def q064 (a b : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (heapsort #[a, b] = if a ≤ b then #[a, b] else #[b, a])

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q065 (a b : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q064 a b) := sorry

def q066 (a b c : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a ≤ b → b ≤ c → heapsort #[a, b, c] = #[a, b, c])

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q067 (a b c : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q066 a b c) := sorry

def q068 (a b c d : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a ≤ b → b ≤ c → c ≤ d → heapsort #[a, b, c, d] = #[a, b, c, d])

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem q069 (a b c d : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q068 a b c d) := sorry

def q070 (a b c : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((buildMaxHeap #[a, b, c])[0]! = max a (max b c))

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem q071 (a b c : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q070 a b c) := sorry

def q072 (a b c : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((heapsort #[a, b, c])[0]! ≤ (heapsort #[a, b, c])[1]! ∧
  (heapsort #[a, b, c])[1]! ≤ (heapsort #[a, b, c])[2]!)

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem q073 (a b c : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q072 a b c) := sorry

def q074 (arr : Array Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q044 arr) ∧
  (q046 arr) ∧
  (q048 arr) ∧
  (∀ i, q050 arr i) ∧
  (∀ i, q052 arr i) ∧
  (∀ i, q054 arr i) ∧
  (∀ i heapSize, q056 arr i heapSize) ∧
  (∀ i, q058 arr i) ∧
  q062 ∧
  (∀ x, q060 x) ∧
  (∀ a b, q064 a b) ∧
  (∀ a b c, q066 a b c) ∧
  (∀ a b c d, q068 a b c d) ∧
  (∀ a b c, q070 a b c) ∧
  (∀ a b c, q072 a b c))

theorem q075 (arr : Array Nat) (_hPre : q008) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q074 arr) := sorry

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

theorem q083 {α : Type} (c : Prop) [Decidable c] (a b : α) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((if c then (pure a : Id α) else pure b).run = if c then a else b) := sorry

theorem q084
    (n : Nat) (arr : Array Nat) (fuel i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((repeatState fuel (buildMaxHeapImpStep n) (arr, i, true)).1 = arr) := sorry

theorem q085
    (n : Nat) (arr : Array Nat) (fuel i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (buildMaxHeapImpLoop n arr fuel i = buildMaxHeap.loop n arr fuel i) := sorry

theorem q086 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (buildMaxHeapImp arr = buildMaxHeap arr) := sorry

theorem q087
    (arr : Array Nat) (i fuel : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((repeatState fuel extractLoopImpStep (arr, i, true)).1 = arr) := sorry

theorem q088
    (arr : Array Nat) (i fuel : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (extractLoopImp arr i fuel = heapsort.extractLoop arr i fuel) := sorry

theorem q089 (arr : Array Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (heapsort arr = heapsortImp arr) := sorry

end HeapsortAlgorithm
