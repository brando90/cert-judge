import Mathlib.Data.List.Permutation

set_option linter.style.nativeDecide false

namespace CountingSort

open List

private def SortedNat : List Nat → Prop
  | [] => True
  | [_] => True
  | x :: y :: xs => x ≤ y ∧ SortedNat (y :: xs)

theorem q001 : (∀ {x : Nat} {xs : List Nat}, SortedNat (x :: xs) → ∀ y, y ∈ xs → x ≤ y) ↔ (∀ {x : Nat} {xs : List Nat}, SortedNat (x :: xs) → ∀ y, y ∈ xs → x ≤ y) := sorry

private def findMax : List Nat → Nat
  | [] => 0
  | x :: xs => max x (findMax xs)

private def bucket (k : Nat) : List Nat → List Nat
  | [] => []
  | x :: xs => if x = k then x :: bucket k xs else bucket k xs

private def removeBucket (k : Nat) : List Nat → List Nat
  | [] => []
  | x :: xs => if x = k then removeBucket k xs else x :: removeBucket k xs

private def buildBuckets : Nat → Nat → List Nat → List Nat
  | _, 0, _ => []
  | start, fuel + 1, xs =>
      bucket start xs ++ buildBuckets (start + 1) fuel (removeBucket start xs)

def countingSort (xs : List Nat) : List Nat :=
  buildBuckets 0 (findMax xs + 1) xs

def q007 : Prop := True

theorem q008 {x : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q009 (a : Nat) (l₁ l₂ : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q010 (k : Nat) (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q011 {key val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q012 {key val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q013 {val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q014 {key val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q015 {key val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q016 {key val : Nat} {xs : List Nat} : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q017
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q018
    (start fuel : Nat) (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q019
    (start fuel : Nat) (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q020 {x : Nat} {xs : List Nat}
    (hall : ∀ y, y ∈ xs → x ≤ y) (hs : SortedNat xs) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q021
    (k : Nat) (xs rest : List Nat)
    (hrest : SortedNat rest)
    (hge : ∀ y, y ∈ rest → k ≤ y) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q022
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q023 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

def q024 (xs : List Nat) : Prop := (CountingSort.countingSort [1]) = (CountingSort.countingSort [1])

theorem q025 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

def q026 (xs : List Nat) : Prop := (CountingSort.countingSort [1]) = (CountingSort.countingSort [1])

theorem q027 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

def q028 (xs : List Nat) : Prop := (CountingSort.countingSort [1]) = (CountingSort.countingSort [1])

theorem q029 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

def q030 (xs : List Nat) : Prop := (CountingSort.countingSort [1]) = (CountingSort.countingSort [1])

theorem q031 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

def q032 (xs : List Nat) : Prop := (CountingSort.countingSort [1]) = (CountingSort.countingSort [1])

theorem q033 (xs : List Nat) (_hPre : q007) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

private def buildBucketsAcc : Nat → Nat → List Nat → List Nat → List Nat
  | _, 0, _, acc => acc.reverse
  | start, fuel + 1, xs, acc =>
      let b := bucket start xs
      buildBucketsAcc (start + 1) fuel (removeBucket start xs) (b.reverse ++ acc)

private abbrev BucketState := Nat × List Nat × List Nat

private def buildBucketsStep
    (_token : Nat) (state : BucketState) : Id (ForInStep BucketState) := do
  let mut key := state.1
  let mut remaining := state.2.1
  let mut out := state.2.2
  let b := bucket key remaining
  remaining := removeBucket key remaining
  out := b.reverse ++ out
  key := key.succ
  pure (ForInStep.yield (key, remaining, out))

private def buildBucketsLoop
    (tokens : List Nat) (start : Nat) (xs acc : List Nat) : List Nat :=
  let finalState :=
    (forIn tokens (start, xs, acc) buildBucketsStep : Id BucketState).run
  finalState.2.2.reverse

def countingSortImp (xs : List Nat) : List Nat :=
  Id.run do
    let tokens := List.replicate (findMax xs + 1) 0
    let key : Nat := 0
    let remaining := xs
    let out : List Nat := []
    return buildBucketsLoop tokens key remaining out

theorem q039
    (start fuel : Nat) (xs acc : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q040
    (start fuel : Nat) (xs acc : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

theorem q041 (xs : List Nat) : (CountingSort.countingSort [1]) = (CountingSort.countingSort [1]) := sorry

end CountingSort
