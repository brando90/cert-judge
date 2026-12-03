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

def q004 (data : List Int) : Prop := (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1])

theorem q005 (data : List Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

def q006 (data : List Int) : Prop := (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1])

theorem q007 (data : List Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

def q008 (data : List Int) : Prop := (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1])

theorem q009 (a b : List Int) (h : a.Perm b) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q010 (data : List Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

def q011 (data : List Int) (c : Int) : Prop := (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1])

theorem q012 (data : List Int) (c : Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

def q013 (data : List Int) : Prop := (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1])

theorem q014 (data : List Int) (hPre : q003 data) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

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

theorem q017 {n : Nat} (as : Vector Int n) (lo hi : Nat) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q018 {n : Nat} {a b c : Vector Int n} {lo hi : Nat}
    (h1 : WinPerm a b lo hi) (h2 : WinPerm b c lo hi) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q019 {n : Nat} {a b : Vector Int n} {lo hi lo' hi' : Nat}
    (h : WinPerm a b lo hi) (h1 : lo' ≤ lo) (h2 : hi ≤ hi') : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q020 {n : Nat} (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q021 {n : Nat} (lo hi : Nat) (hhi : hi < n) (pivot : Int) (as0 : Vector Int n) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q022 {n : Nat} (c : Bool) (as : Vector Int n) (lo hi i j : Nat) (hi' : i < n) (hj' : j < n)
    (h1 : lo ≤ i) (h2 : i ≤ hi) (h3 : lo ≤ j) (h4 : j ≤ hi) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q023 {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n)
    (hlh : lo < hi) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q024 {n : Nat} (as : Vector Int n) (lo hi : Nat) (w : lo ≤ hi) (hlo : lo < n) (hhi : hi < n) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

theorem q025 (arr : Array Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

end QSortProof

theorem q026 (data : List Int) : (StatisticsMedianLow.benchmark_median_low [1]) = (StatisticsMedianLow.benchmark_median_low [1]) := sorry

end StatisticsMedianLow
