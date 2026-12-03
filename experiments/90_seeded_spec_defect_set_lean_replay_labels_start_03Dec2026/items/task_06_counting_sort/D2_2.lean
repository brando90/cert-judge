import Mathlib.Data.List.Permutation

set_option linter.style.nativeDecide false

namespace CountingSort

open List

private def SortedNat : List Nat → Prop
  | [] => True
  | [_] => True
  | x :: y :: xs => x ≤ y ∧ SortedNat (y :: xs)

theorem q001 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ {x : Nat} {xs : List Nat}, SortedNat (x :: xs) → ∀ y, y ∈ xs → x ≤ y) := sorry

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

theorem q008 {x : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (x ∈ xs → x ≤ findMax xs) := sorry

theorem q009 (a : Nat) (l₁ l₂ : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (List.Perm (l₁ ++ a :: l₂) (a :: l₁ ++ l₂)) := sorry

theorem q010 (k : Nat) (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (List.Perm (bucket k xs ++ removeBucket k xs) xs) := sorry

theorem q011 {key val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ bucket key xs → val = key) := sorry

theorem q012 {key val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ bucket key xs → val ∈ xs) := sorry

theorem q013 {val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ xs → val ∈ bucket val xs) := sorry

theorem q014 {key val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ removeBucket key xs → val ∈ xs) := sorry

theorem q015 {key val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ removeBucket key xs → val ≠ key) := sorry

theorem q016 {key val : Nat} {xs : List Nat} : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (val ∈ xs → val ≠ key → val ∈ removeBucket key xs) := sorry

theorem q017
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (List.Perm (buildBuckets start fuel xs) xs) := sorry

theorem q018
    (start fuel : Nat) (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ y, y ∈ buildBuckets start fuel xs → y ∈ xs) := sorry

theorem q019
    (start fuel : Nat) (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ y, y ∈ xs → start ≤ y → y < start + fuel →
      y ∈ buildBuckets start fuel xs) := sorry

theorem q020 {x : Nat} {xs : List Nat}
    (hall : ∀ y, y ∈ xs → x ≤ y) (hs : SortedNat xs) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (SortedNat (x :: xs)) := sorry

theorem q021
    (k : Nat) (xs rest : List Nat)
    (hrest : SortedNat rest)
    (hge : ∀ y, y ∈ rest → k ≤ y) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (SortedNat (bucket k xs ++ rest)) := sorry

theorem q022
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (SortedNat (buildBuckets start fuel xs)) := sorry

theorem q023 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ y, y ∈ xs → 0 ≤ y ∧ y < 0 + (findMax xs + 1)) := sorry

def q024 (xs : List Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (SortedNat (countingSort xs))

theorem q025 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q024 xs) := sorry

def q026 (xs : List Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (List.Perm (countingSort xs) xs)

theorem q027 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q026 xs) := sorry

def q028 (xs : List Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (match countingSort xs with
  | [] => True
  | h :: _ => ∀ y, y ∈ xs → h ≤ y)

theorem q029 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q028 xs) := sorry

def q030 (xs : List Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ y, y ∈ countingSort xs ↔ y ∈ xs)

theorem q031 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q030 xs) := sorry

def q032 (xs : List Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q024 xs ∧
  q026 xs ∧
  q028 xs ∧
  q030 xs)

theorem q033 (xs : List Nat) (_hPre : q007) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q032 xs) := sorry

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
    (start fuel : Nat) (xs acc : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (buildBucketsAcc start fuel xs acc = acc.reverse ++ buildBuckets start fuel xs) := sorry

theorem q040
    (start fuel : Nat) (xs acc : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (buildBucketsLoop (List.replicate fuel 0) start xs acc =
      buildBucketsAcc start fuel xs acc) := sorry

theorem q041 (xs : List Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (countingSort xs = countingSortImp xs) := sorry

end CountingSort
