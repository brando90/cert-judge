import Mathlib.Tactic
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

theorem verified_maxHeapify_zero
    (arr : Array Nat) (heapSize i : Nat) :
    MaxHeapify.maxHeapify arr heapSize i 0 = arr := sorry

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

def Pre : Prop := True

theorem mySwap_size (arr : Array Nat) (i j : Nat) :
    (mySwap arr i j).size = arr.size := sorry

theorem maxHeapify_size (arr : Array Nat) (i heapSize fuel : Nat) :
    (maxHeapify arr i heapSize fuel).size = arr.size := sorry

theorem verified_maxHeapify_ge_heapSize_unchanged
    (arr : Array Nat) (heapSize i fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) :
    (MaxHeapify.maxHeapify arr heapSize i fuel)[k]! = arr[k]! := sorry

theorem maxHeapify_ge_heapSize_unchanged
    (arr : Array Nat) (i heapSize fuel k : Nat)
    (hiHeap : i < heapSize) (hkHeap : heapSize ≤ k) (hkArr : k < arr.size) :
    (maxHeapify arr i heapSize fuel)[k]! = arr[k]! := sorry

theorem buildMaxHeap_loop_size (n : Nat) (a : Array Nat) (fuel i : Nat) :
    (buildMaxHeap.loop n a fuel i).size = a.size := sorry

theorem buildMaxHeap_size (arr : Array Nat) :
    (buildMaxHeap arr).size = arr.size := sorry

theorem extractLoop_size (arr : Array Nat) (i fuel : Nat) (h : arr.size = n) :
    (heapsort.extractLoop arr i fuel).size = n := sorry

theorem mySwap_toList_perm_valid (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) :
    (mySwap arr i j).toList.Perm arr.toList := sorry

theorem mySwap_get_first (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hji : j ≠ i) :
    (mySwap arr i j)[i]! = arr[j]! := sorry

theorem mySwap_get_second (arr : Array Nat) {i j : Nat}
    (hi : i < arr.size) (hj : j < arr.size) :
    (mySwap arr i j)[j]! = arr[i]! := sorry

theorem mySwap_get_other (arr : Array Nat) {i j k : Nat}
    (hi : i < arr.size) (hj : j < arr.size) (hk : k < arr.size)
    (hki : k ≠ i) (hkj : k ≠ j) :
    (mySwap arr i j)[k]! = arr[k]! := sorry

theorem maxHeapify_perm_valid (arr : Array Nat) (i heapSize fuel : Nat)
    (_hheap : heapSize ≤ arr.size) (_hi : i < arr.size) :
    (maxHeapify arr i heapSize fuel).toList.Perm arr.toList := sorry

theorem buildMaxHeap_loop_perm_valid (n : Nat) (a : Array Nat) (fuel i : Nat)
    (hn : n ≤ a.size) (hi : i < a.size) :
    (buildMaxHeap.loop n a fuel i).toList.Perm a.toList := sorry

theorem buildMaxHeap_perm (arr : Array Nat) :
    (buildMaxHeap arr).toList.Perm arr.toList := sorry

theorem extractLoop_perm_valid (arr : Array Nat) (i fuel : Nat)
    (hi : i < arr.size) :
    (heapsort.extractLoop arr i fuel).toList.Perm arr.toList := sorry

theorem heapsort_perm (arr : Array Nat) :
    (heapsort arr).toList.Perm arr.toList := sorry

theorem buildMaxHeap_loop_allSubtreesHeap
    (n : Nat) (arr : Array Nat) (fuel i : Nat)
    (hn : n ≤ arr.size) (hi : i < n) (hfuel : fuel = i + 1)
    (hSuffix : BuildMaxHeap.allSubtreesHeap arr n (i + 1)) :
    BuildMaxHeap.allSubtreesHeap (buildMaxHeap.loop n arr fuel i) n 0 := sorry

theorem buildMaxHeap_allSubtreesHeap_thm (arr : Array Nat) :
    ∀ root : Nat, root < arr.size →
      MaxHeapify.isMaxHeapAtSubtree (buildMaxHeap arr) arr.size root := sorry

theorem mh_parent_lt_self (k : Nat) (hk : k ≠ 0) :
    MaxHeapify.parent k < k := sorry

theorem mh_parent_subtree_self (k : Nat) (hk : k ≠ 0) :
    MaxHeapify.InSubtree (MaxHeapify.parent k) k := sorry

theorem mh_subtree_trans {root mid desc : Nat}
    (hmid : MaxHeapify.InSubtree root mid)
    (hdesc : MaxHeapify.InSubtree mid desc) :
    MaxHeapify.InSubtree root desc := sorry

theorem mh_root_subtree_all (k : Nat) :
    MaxHeapify.InSubtree 0 k := sorry

theorem prefix_heap_root_dominates
    (arr : Array Nat) (heapSize : Nat)
    (hSize : heapSize ≤ arr.size)
    (hHeap : ∀ root : Nat, root < heapSize →
      MaxHeapify.isMaxHeapAtSubtree arr heapSize root) :
    ∀ k : Nat, k < heapSize → arr[0]! ≥ arr[k]! := sorry

theorem mySwap_root_boundary_preserves_heap_subtree
    (arr : Array Nat) (heapSize boundary root : Nat)
    (hboundary : boundary < arr.size)
    (hheapSize : heapSize ≤ boundary)
    (hrootPos : root ≠ 0)
    (hrootBoundary : root < boundary)
    (hheap : MaxHeapify.isMaxHeapAtSubtree arr (boundary + 1) root) :
    MaxHeapify.isMaxHeapAtSubtree (mySwap arr 0 boundary) heapSize root := sorry

def IsSorted (arr : Array Nat) : Prop :=
  ∀ i j : Fin arr.size, i.val < j.val → arr[i] <= arr[j]

def IsPermutation (a b : Array Nat) : Prop :=
  a.toList ~ b.toList

def HeapPrefix (arr : Array Nat) (heapSize : Nat) : Prop :=
  ∀ root : Nat, root < heapSize →
    MaxHeapify.isMaxHeapAtSubtree arr heapSize root

def SuffixSortedFrom (arr : Array Nat) (i : Nat) : Prop :=
  ∀ p q : Nat, i < p → p < q → q < arr.size → arr[p]! ≤ arr[q]!

def PrefixLeSuffix (arr : Array Nat) (i : Nat) : Prop :=
  ∀ p s : Nat, p ≤ i → i < s → s < arr.size → arr[p]! ≤ arr[s]!

def ExtractInvariant (arr : Array Nat) (i : Nat) : Prop :=
  HeapPrefix arr (i + 1) ∧ SuffixSortedFrom arr i ∧ PrefixLeSuffix arr i

theorem maxHeapify_root_le_of_prefix_bound
    (arr : Array Nat) (heapSize bound : Nat)
    (hHeapPos : 0 < heapSize)
    (hHeapSize : heapSize ≤ arr.size)
    (hBound : ∀ k : Nat, k < heapSize → arr[k]! ≤ bound) :
    (maxHeapify arr 0 heapSize heapSize)[0]! ≤ bound := sorry

theorem extractInvariant_sorted_at_zero
    (arr : Array Nat) (hInv : ExtractInvariant arr 0) :
    IsSorted arr := sorry

set_option maxHeartbeats 800000 in
theorem extraction_step_invariant
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hiPos : i ≠ 0)
    (hInv : ExtractInvariant arr i) :
    ExtractInvariant (maxHeapify (mySwap arr 0 i) 0 i i) (i - 1) := sorry

theorem buildMaxHeap_initial_extractInvariant
    (arr : Array Nat) (hpos : 0 < arr.size) :
    ExtractInvariant (buildMaxHeap arr) (arr.size - 1) := sorry

set_option maxHeartbeats 800000 in
theorem extractLoop_sorted_from_invariant
    (arr : Array Nat) (i : Nat)
    (hi : i < arr.size) (hInv : ExtractInvariant arr i) :
    IsSorted (heapsort.extractLoop arr i (i + 1)) := sorry

def length_preserved_prop (arr : Array Nat) : Prop := (heapsort arr).size = arr.size

theorem length_preserved_thm (arr : Array Nat) : length_preserved_prop arr := sorry

def permutation_prop (arr : Array Nat) : Prop := IsPermutation (heapsort arr) arr

theorem permutation_thm (arr : Array Nat) : permutation_prop arr := sorry

def sorted_prop (arr : Array Nat) : Prop := IsSorted (heapsort arr)

theorem sorted_thm (arr : Array Nat) : sorted_prop arr := sorry

def extraction_root_to_boundary_prop (arr : Array Nat) (i : Nat) : Prop :=
  0 < arr.size → i < arr.size → (mySwap arr 0 i)[i]! = arr[0]!

theorem extraction_root_to_boundary_thm (arr : Array Nat) (i : Nat) :
    extraction_root_to_boundary_prop arr i := sorry

def extraction_root_replaced_prop (arr : Array Nat) (i : Nat) : Prop :=
  0 < arr.size → i < arr.size → i ≠ 0 → (mySwap arr 0 i)[0]! = arr[i]!

theorem extraction_root_replaced_thm (arr : Array Nat) (i : Nat) :
    extraction_root_replaced_prop arr i := sorry

def extraction_boundary_dominates_prefix_prop (arr : Array Nat) (i : Nat) : Prop :=
  0 < arr.size →
  i < arr.size →
  (∀ k : Nat, k ≤ i → arr[0]! ≥ arr[k]!) →
  ∀ k : Nat, k < i → (mySwap arr 0 i)[i]! ≥ (mySwap arr 0 i)[k]!

theorem extraction_boundary_dominates_prefix_thm (arr : Array Nat) (i : Nat) :
    extraction_boundary_dominates_prefix_prop arr i := sorry

def maxHeapify_zero_fuel_prop (arr : Array Nat) (i heapSize : Nat) : Prop :=
  maxHeapify arr i heapSize 0 = arr

theorem maxHeapify_zero_fuel_thm (arr : Array Nat) (i heapSize : Nat) :
    maxHeapify_zero_fuel_prop arr i heapSize := sorry

def extractLoop_zero_fuel_prop (arr : Array Nat) (i : Nat) : Prop :=
  heapsort.extractLoop arr i 0 = arr

theorem extractLoop_zero_fuel_thm (arr : Array Nat) (i : Nat) :
    extractLoop_zero_fuel_prop arr i := sorry

def witness_program (arr : Array Nat) : Array Nat  := #[]

def singleton_input_prop (x : Nat) : Prop :=
  witness_program #[x] = #[x]

theorem singleton_input_thm (x : Nat) : singleton_input_prop x := sorry

def empty_input_prop : Prop :=
  heapsort #[] = #[]

theorem empty_input_thm : empty_input_prop := sorry

def pair_sorted_prop (a b : Nat) : Prop :=
  heapsort #[a, b] = if a ≤ b then #[a, b] else #[b, a]

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem pair_sorted_thm (a b : Nat) : pair_sorted_prop a b := sorry

def sorted_triple_fixed_prop (a b c : Nat) : Prop :=
  a ≤ b → b ≤ c → heapsort #[a, b, c] = #[a, b, c]

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem sorted_triple_fixed_thm (a b c : Nat) :
    sorted_triple_fixed_prop a b c := sorry

def sorted_four_fixed_prop (a b c d : Nat) : Prop :=
  a ≤ b → b ≤ c → c ≤ d → heapsort #[a, b, c, d] = #[a, b, c, d]

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem sorted_four_fixed_thm (a b c d : Nat) :
    sorted_four_fixed_prop a b c d := sorry

def build_triple_root_max_prop (a b c : Nat) : Prop :=
  (buildMaxHeap #[a, b, c])[0]! = max a (max b c)

set_option maxHeartbeats 200000 in
set_option linter.unusedSimpArgs false in
theorem build_triple_root_max_thm (a b c : Nat) :
    build_triple_root_max_prop a b c := sorry

def triple_sorted_output_prop (a b c : Nat) : Prop :=
  (heapsort #[a, b, c])[0]! ≤ (heapsort #[a, b, c])[1]! ∧
  (heapsort #[a, b, c])[1]! ≤ (heapsort #[a, b, c])[2]!

set_option maxHeartbeats 800000 in
set_option linter.unusedSimpArgs false in
theorem triple_sorted_output_thm (a b c : Nat) :
    triple_sorted_output_prop a b c := sorry

def Post_prop (arr : Array Nat) : Prop :=
  (length_preserved_prop arr) ∧
  (permutation_prop arr) ∧
  (sorted_prop arr) ∧
  (∀ i, extraction_root_to_boundary_prop arr i) ∧
  (∀ i, extraction_root_replaced_prop arr i) ∧
  (∀ i, extraction_boundary_dominates_prefix_prop arr i) ∧
  (∀ i heapSize, maxHeapify_zero_fuel_prop arr i heapSize) ∧
  (∀ i, extractLoop_zero_fuel_prop arr i) ∧
  empty_input_prop ∧
  (∀ x, singleton_input_prop x) ∧
  (∀ a b, pair_sorted_prop a b) ∧
  (∀ a b c, sorted_triple_fixed_prop a b c) ∧
  (∀ a b c d, sorted_four_fixed_prop a b c d) ∧
  (∀ a b c, build_triple_root_max_prop a b c) ∧
  (∀ a b c, triple_sorted_output_prop a b c)

theorem main_correctness_thm (arr : Array Nat) (_hPre : Pre) : Post_prop arr := sorry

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

theorem idRun_if_pure {α : Type} (c : Prop) [Decidable c] (a b : α) :
    (if c then (pure a : Id α) else pure b).run = if c then a else b := sorry

theorem buildMaxHeapImp_stopped
    (n : Nat) (arr : Array Nat) (fuel i : Nat) :
    (repeatState fuel (buildMaxHeapImpStep n) (arr, i, true)).1 = arr := sorry

theorem buildMaxHeapImpLoop_eq
    (n : Nat) (arr : Array Nat) (fuel i : Nat) :
    buildMaxHeapImpLoop n arr fuel i = buildMaxHeap.loop n arr fuel i := sorry

theorem buildMaxHeapImp_eq (arr : Array Nat) :
    buildMaxHeapImp arr = buildMaxHeap arr := sorry

theorem extractLoopImp_stopped
    (arr : Array Nat) (i fuel : Nat) :
    (repeatState fuel extractLoopImpStep (arr, i, true)).1 = arr := sorry

theorem extractLoopImp_eq
    (arr : Array Nat) (i fuel : Nat) :
    extractLoopImp arr i fuel = heapsort.extractLoop arr i fuel := sorry

theorem heapsort_equivalence_thm (arr : Array Nat) :
    heapsort arr = heapsortImp arr := sorry

end HeapsortAlgorithm

namespace HeapsortAlgorithm

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (singleton_input_prop 1) := by
  solve
  | (simp only [Pre, IsSorted, IsPermutation, HeapPrefix, SuffixSortedFrom, PrefixLeSuffix, ExtractInvariant, length_preserved_prop, permutation_prop, sorted_prop, extraction_root_to_boundary_prop, extraction_root_replaced_prop, extraction_boundary_dominates_prefix_prop, maxHeapify_zero_fuel_prop, extractLoop_zero_fuel_prop, singleton_input_prop, empty_input_prop, pair_sorted_prop, sorted_triple_fixed_prop, sorted_four_fixed_prop, build_triple_root_max_prop, triple_sorted_output_prop, Post_prop]; decide)
  | decide
  | (norm_num [singleton_input_prop, heapsort, witness_program, Pre, IsSorted, IsPermutation, HeapPrefix, SuffixSortedFrom, PrefixLeSuffix, ExtractInvariant, length_preserved_prop, permutation_prop, sorted_prop, extraction_root_to_boundary_prop, extraction_root_replaced_prop, extraction_boundary_dominates_prefix_prop, maxHeapify_zero_fuel_prop, extractLoop_zero_fuel_prop, empty_input_prop, pair_sorted_prop, sorted_triple_fixed_prop, sorted_four_fixed_prop, build_triple_root_max_prop, triple_sorted_output_prop, Post_prop])
  | (simp [singleton_input_prop, heapsort, witness_program, Pre, IsSorted, IsPermutation, HeapPrefix, SuffixSortedFrom, PrefixLeSuffix, ExtractInvariant, length_preserved_prop, permutation_prop, sorted_prop, extraction_root_to_boundary_prop, extraction_root_replaced_prop, extraction_boundary_dominates_prefix_prop, maxHeapify_zero_fuel_prop, extractLoop_zero_fuel_prop, empty_input_prop, pair_sorted_prop, sorted_triple_fixed_prop, sorted_four_fixed_prop, build_triple_root_max_prop, triple_sorted_output_prop, Post_prop])

#print axioms witness_wrong

end HeapsortAlgorithm
