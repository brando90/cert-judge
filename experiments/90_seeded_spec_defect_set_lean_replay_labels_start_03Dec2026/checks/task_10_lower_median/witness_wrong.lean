import Mathlib.Tactic
import Std

namespace StatisticsMedianLow

open Std

def nthOrZero (xs : List Int) (idx : Nat) : Int :=
  (xs[idx]?).getD 0

def median_low (data : List Int) : Int :=
  let sorted := data.mergeSort (· ≤ ·)
  let n := sorted.length
  if n == 0 then
    0
  else if n % 2 == 1 then
    nthOrZero sorted (n / 2)
  else
    nthOrZero sorted (n / 2 - 1)

def benchmark_median_low (data : List Int) : Int :=
  median_low data

def Pre (data : List Int) : Prop := data ≠ []

def witness_program (data : List Int) : Int  := 0

def odd_index_prop (data : List Int) : Prop :=
  Pre data →
    let sorted := data.mergeSort (· ≤ ·)
    let n := sorted.length
    n % 2 = 1 → witness_program data = nthOrZero sorted (n / 2)

theorem odd_index_thm (data : List Int) : odd_index_prop data := sorry

def even_index_prop (data : List Int) : Prop :=
  Pre data →
    let sorted := data.mergeSort (· ≤ ·)
    let n := sorted.length
    n % 2 = 0 → benchmark_median_low data = nthOrZero sorted (n / 2 - 1)

theorem even_index_thm (data : List Int) : even_index_prop data := sorry

def permutation_invariance_prop (data : List Int) : Prop :=
  ∀ perm, List.Perm perm data → benchmark_median_low perm = benchmark_median_low data

theorem mergeSort_perm_eq (a b : List Int) (h : a.Perm b) :
    a.mergeSort (fun x y => decide (x ≤ y)) = b.mergeSort (fun x y => decide (x ≤ y)) := sorry

theorem permutation_invariance_thm (data : List Int) : permutation_invariance_prop data := sorry

def shift_invariance_prop (data : List Int) (c : Int) : Prop :=
  Pre data →
    benchmark_median_low (data.map (fun x => x + c)) = benchmark_median_low data + c

theorem shift_invariance_thm (data : List Int) (c : Int) : shift_invariance_prop data c := sorry

def Post_prop (data : List Int) : Prop :=
  (odd_index_prop data) ∧
  (even_index_prop data) ∧
  (permutation_invariance_prop data) ∧
  (∀ c, shift_invariance_prop data c)

theorem correctness_thm (data : List Int) (hPre : Pre data) : Post_prop data := sorry

def nthOrZeroImp (xs : Array Int) (idx : Nat) : Int :=
  (xs[idx]?).getD 0

def median_lowImp (data : List Int) : Int :=
  Id.run do
    let mut arr : Array Int := #[]
    for x in data do
      arr := arr.push x
    if arr.isEmpty then
      return 0
    let sorted := arr.qsort (· < ·)
    let n := sorted.size
    if n % 2 == 1 then
      return nthOrZeroImp sorted (n / 2)
    else
      return nthOrZeroImp sorted (n / 2 - 1)

namespace QSortProof

structure WinPerm {n : Nat} (as0 as : Vector Int n) (lo hi : Nat) : Prop where
  frame : ∀ t (ht : t < n), (t < lo ∨ hi < t) → as[t] = as0[t]
  mem : ∀ t (ht : t < n), lo ≤ t → t ≤ hi →
    ∃ t', ∃ ht' : t' < n, lo ≤ t' ∧ t' ≤ hi ∧ as[t] = as0[t']
  perm : as.toList.Perm as0.toList

theorem WinPerm.refl {n : Nat} (as : Vector Int n) (lo hi : Nat) : WinPerm as as lo hi := sorry

theorem WinPerm.trans {n : Nat} {a b c : Vector Int n} {lo hi : Nat}
    (h1 : WinPerm a b lo hi) (h2 : WinPerm b c lo hi) : WinPerm a c lo hi := sorry

theorem WinPerm.widen {n : Nat} {a b : Vector Int n} {lo hi lo' hi' : Nat}
    (h : WinPerm a b lo hi) (h1 : lo' ≤ lo) (h2 : hi ≤ hi') : WinPerm a b lo' hi' := sorry

theorem WinPerm.swap {n : Nat} (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) :
    WinPerm as (as.swap i j hi' hj') lo hi := sorry

theorem loop_spec {n : Nat} (lo hi : Nat) (hhi : hi < n) (pivot : Int) (as0 : Vector Int n) :
    ∀ (as : Vector Int n) (i k : Nat) (ilo : lo ≤ i) (ik : i ≤ k) (w : k ≤ hi),
    WinPerm as0 as lo hi →
    (∀ t (ht : t < n), lo ≤ t → t < i → as[t] < pivot) →
    (∀ t (ht : t < n), i ≤ t → t < k → ¬ as[t] < pivot) →
    as[hi] = pivot →
    (i < k ∨ ∃ j, ∃ hj : j < n, k ≤ j ∧ j < hi ∧ ¬ as[j] < pivot) →
    let r := Array.qpartition.loop (fun a b => decide (a < b)) lo hi hhi pivot as i k ilo ik w
    WinPerm as0 r.2 lo hi ∧ r.1.1 < hi ∧
    (∀ hm : r.1.1 < n, r.2[r.1.1] = pivot) ∧
    (∀ t (ht : t < n), lo ≤ t → t < r.1.1 → r.2[t] < pivot) ∧
    (∀ t (ht : t < n), r.1.1 < t → t ≤ hi → ¬ r.2[t] < pivot) := sorry

theorem cond_swap_winperm {n : Nat} (c : Bool) (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) :
    WinPerm as (if c = true then as.swap i j hi' hj' else as) lo hi := sorry

theorem qpartition_spec {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n)
    (hlh : lo < hi) :
    let r := Array.qpartition as (fun a b => decide (a < b)) lo hi w hlo hhi
    WinPerm as r.2 lo hi ∧ r.1.1 < hi ∧
    (∀ (hm : r.1.1 < n) t (ht : t < n), lo ≤ t → t < r.1.1 → r.2[t] < r.2[r.1.1]) ∧
    (∀ (hm : r.1.1 < n) t (ht : t < n), r.1.1 < t → t ≤ hi → ¬ r.2[t] < r.2[r.1.1]) := sorry

theorem sort_spec {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n) :
    WinPerm as (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi) lo hi ∧
    ∀ a b (ha : a < n) (hb : b < n), lo ≤ a → a ≤ b → b ≤ hi →
      (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi)[a] ≤
      (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi)[b] := sorry

theorem qsort_toList_eq_mergeSort (arr : Array Int) :
    (arr.qsort (· < ·)).toList = arr.toList.mergeSort (· ≤ ·) := sorry

end QSortProof

theorem median_low_equivalence_thm (data : List Int) :
  benchmark_median_low data = median_lowImp data := sorry

end StatisticsMedianLow

namespace StatisticsMedianLow

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (odd_index_prop [1]) := by
  solve
  | (simp only [Pre, odd_index_prop, even_index_prop, permutation_invariance_prop, shift_invariance_prop, Post_prop]; decide)
  | decide
  | (norm_num [odd_index_prop, benchmark_median_low, witness_program, Pre, even_index_prop, permutation_invariance_prop, shift_invariance_prop, Post_prop])
  | (simp [odd_index_prop, benchmark_median_low, witness_program, Pre, even_index_prop, permutation_invariance_prop, shift_invariance_prop, Post_prop])

#print axioms witness_wrong

end StatisticsMedianLow
