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

def q003 (data : List Int) : Prop := data ≠ []

def q004 (data : List Int) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q003 data →
    let sorted := data.mergeSort (· ≤ ·)
    let n := sorted.length
    n % 2 = 1 → benchmark_median_low data = nthOrZero sorted (n / 2))

theorem q005 (data : List Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q004 data) := sorry

def q006 (data : List Int) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q003 data →
    let sorted := data.mergeSort (· ≤ ·)
    let n := sorted.length
    n % 2 = 0 → benchmark_median_low data = nthOrZero sorted (n / 2 - 1))

theorem q007 (data : List Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q006 data) := sorry

def q008 (data : List Int) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ perm, List.Perm perm data → benchmark_median_low perm = benchmark_median_low data)

theorem q009 (a b : List Int) (h : a.Perm b) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a.mergeSort (fun x y => decide (x ≤ y)) = b.mergeSort (fun x y => decide (x ≤ y))) := sorry

theorem q010 (data : List Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q008 data) := sorry

def q011 (data : List Int) (c : Int) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q003 data →
    benchmark_median_low (data.map (fun x => x + c)) = benchmark_median_low data + c)

theorem q012 (data : List Int) (c : Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q011 data c) := sorry

def q013 (data : List Int) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q004 data) ∧
  (q006 data) ∧
  (q008 data) ∧
  (∀ c, q011 data c))

theorem q014 (data : List Int) (hPre : q003 data) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 data) := sorry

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

theorem q017 {n : Nat} (as : Vector Int n) (lo hi : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm as as lo hi) := sorry

theorem q018 {n : Nat} {a b c : Vector Int n} {lo hi : Nat}
    (h1 : WinPerm a b lo hi) (h2 : WinPerm b c lo hi) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm a c lo hi) := sorry

theorem q019 {n : Nat} {a b : Vector Int n} {lo hi lo' hi' : Nat}
    (h : WinPerm a b lo hi) (h1 : lo' ≤ lo) (h2 : hi ≤ hi') : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm a b lo' hi') := sorry

theorem q020 {n : Nat} (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm as (as.swap i j hi' hj') lo hi) := sorry

theorem q021 {n : Nat} (lo hi : Nat) (hhi : hi < n) (pivot : Int) (as0 : Vector Int n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ (as : Vector Int n) (i k : Nat) (ilo : lo ≤ i) (ik : i ≤ k) (w : k ≤ hi),
    WinPerm as0 as lo hi →
    (∀ t (ht : t < n), lo ≤ t → t < i → as[t] < pivot) →
    (∀ t (ht : t < n), i ≤ t → t < k → ¬ as[t] < pivot) →
    as[hi] = pivot →
    (i < k ∨ ∃ j, ∃ hj : j < n, k ≤ j ∧ j < hi ∧ ¬ as[j] < pivot) →
    let r := Array.qpartition.loop (fun a b => decide (a < b)) lo hi hhi pivot as i k ilo ik w
    WinPerm as0 r.2 lo hi ∧ r.1.1 < hi ∧
    (∀ hm : r.1.1 < n, r.2[r.1.1] = pivot) ∧
    (∀ t (ht : t < n), lo ≤ t → t < r.1.1 → r.2[t] < pivot) ∧
    (∀ t (ht : t < n), r.1.1 < t → t ≤ hi → ¬ r.2[t] < pivot)) := sorry

theorem q022 {n : Nat} (c : Bool) (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm as (if c = true then as.swap i j hi' hj' else as) lo hi) := sorry

theorem q023 {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n)
    (hlh : lo < hi) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (let r := Array.qpartition as (fun a b => decide (a < b)) lo hi w hlo hhi
    WinPerm as r.2 lo hi ∧ r.1.1 < hi ∧
    (∀ (hm : r.1.1 < n) t (ht : t < n), lo ≤ t → t < r.1.1 → r.2[t] < r.2[r.1.1]) ∧
    (∀ (hm : r.1.1 < n) t (ht : t < n), r.1.1 < t → t ≤ hi → ¬ r.2[t] < r.2[r.1.1])) := sorry

theorem q024 {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (WinPerm as (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi) lo hi ∧
    ∀ a b (ha : a < n) (hb : b < n), lo ≤ a → a ≤ b → b ≤ hi →
      (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi)[a] ≤
      (Array.qsort.sort (fun a b => decide (a < b)) as lo hi w hlo hhi)[b]) := sorry

theorem q025 (arr : Array Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((arr.qsort (· < ·)).toList = arr.toList.mergeSort (· ≤ ·)) := sorry

end QSortProof

theorem q026 (data : List Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_median_low data = median_lowImp data) := sorry

end StatisticsMedianLow
