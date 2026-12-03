import Mathlib.Tactic
import Mathlib.Data.List.Permutation

set_option linter.style.nativeDecide false

namespace CountingSort

open List

private def SortedNat : List Nat → Prop
  | [] => True
  | [_] => True
  | x :: y :: xs => x ≤ y ∧ SortedNat (y :: xs)

theorem SortedNat.head_le_all :
    ∀ {x : Nat} {xs : List Nat}, SortedNat (x :: xs) → ∀ y, y ∈ xs → x ≤ y := sorry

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

def Pre : Prop := True

theorem le_findMax_of_mem {x : Nat} {xs : List Nat} :
    x ∈ xs → x ≤ findMax xs := sorry

theorem perm_middle_front (a : Nat) (l₁ l₂ : List Nat) :
    List.Perm (l₁ ++ a :: l₂) (a :: l₁ ++ l₂) := sorry

theorem bucket_append_remove_perm (k : Nat) (xs : List Nat) :
    List.Perm (bucket k xs ++ removeBucket k xs) xs := sorry

theorem mem_bucket_eq {key val : Nat} {xs : List Nat} :
    val ∈ bucket key xs → val = key := sorry

theorem mem_of_mem_bucket {key val : Nat} {xs : List Nat} :
    val ∈ bucket key xs → val ∈ xs := sorry

theorem mem_bucket_self {val : Nat} {xs : List Nat} :
    val ∈ xs → val ∈ bucket val xs := sorry

theorem mem_of_mem_removeBucket {key val : Nat} {xs : List Nat} :
    val ∈ removeBucket key xs → val ∈ xs := sorry

theorem ne_of_mem_removeBucket {key val : Nat} {xs : List Nat} :
    val ∈ removeBucket key xs → val ≠ key := sorry

theorem mem_removeBucket_of_ne {key val : Nat} {xs : List Nat} :
    val ∈ xs → val ≠ key → val ∈ removeBucket key xs := sorry

theorem buildBuckets_perm
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) :
    List.Perm (buildBuckets start fuel xs) xs := sorry

theorem buildBuckets_subset_source
    (start fuel : Nat) (xs : List Nat) :
    ∀ y, y ∈ buildBuckets start fuel xs → y ∈ xs := sorry

theorem source_subset_buildBuckets
    (start fuel : Nat) (xs : List Nat) :
    ∀ y, y ∈ xs → start ≤ y → y < start + fuel →
      y ∈ buildBuckets start fuel xs := sorry

theorem SortedNat.cons_of_le_all {x : Nat} {xs : List Nat}
    (hall : ∀ y, y ∈ xs → x ≤ y) (hs : SortedNat xs) :
    SortedNat (x :: xs) := sorry

theorem SortedNat.bucket_append
    (k : Nat) (xs rest : List Nat)
    (hrest : SortedNat rest)
    (hge : ∀ y, y ∈ rest → k ≤ y) :
    SortedNat (bucket k xs ++ rest) := sorry

theorem buildBuckets_sorted
    (start fuel : Nat) (xs : List Nat)
    (hrange : ∀ y, y ∈ xs → start ≤ y ∧ y < start + fuel) :
    SortedNat (buildBuckets start fuel xs) := sorry

theorem countingSort_range (xs : List Nat) :
    ∀ y, y ∈ xs → 0 ≤ y ∧ y < 0 + (findMax xs + 1) := sorry

def sorted_prop (xs : List Nat) : Prop := SortedNat (countingSort xs)

theorem sorted_thm (xs : List Nat) : sorted_prop xs := sorry

def witness_program (xs : List Nat) : List Nat  := []

def permutation_prop (xs : List Nat) : Prop := List.Perm (witness_program xs) xs

theorem permutation_thm (xs : List Nat) : permutation_prop xs := sorry

def minimum_front_prop (xs : List Nat) : Prop :=
  match countingSort xs with
  | [] => True
  | h :: _ => ∀ y, y ∈ xs → h ≤ y

theorem minimum_front_thm (xs : List Nat) :
    minimum_front_prop xs := sorry

def membership_preservation_prop (xs : List Nat) : Prop :=
  ∀ y, y ∈ countingSort xs ↔ y ∈ xs

theorem membership_preservation_thm (xs : List Nat) :
    membership_preservation_prop xs := sorry

def Post_prop (xs : List Nat) : Prop :=
  sorted_prop xs ∧
  permutation_prop xs ∧
  minimum_front_prop xs ∧
  membership_preservation_prop xs

theorem main_correctness_thm (xs : List Nat) (_hPre : Pre) : Post_prop xs := sorry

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

theorem buildBucketsAcc_eq
    (start fuel : Nat) (xs acc : List Nat) :
    buildBucketsAcc start fuel xs acc = acc.reverse ++ buildBuckets start fuel xs := sorry

theorem buildBucketsLoop_replicate_eq_acc
    (start fuel : Nat) (xs acc : List Nat) :
    buildBucketsLoop (List.replicate fuel 0) start xs acc =
      buildBucketsAcc start fuel xs acc := sorry

theorem countingSort_equivalence_thm (xs : List Nat) :
    countingSort xs = countingSortImp xs := sorry

end CountingSort

namespace CountingSort

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (permutation_prop [1]) := by
  solve
  | (simp only [Pre, sorted_prop, permutation_prop, minimum_front_prop, membership_preservation_prop, Post_prop]; decide)
  | decide
  | (norm_num [permutation_prop, countingSort, witness_program, Pre, sorted_prop, minimum_front_prop, membership_preservation_prop, Post_prop])
  | (simp [permutation_prop, countingSort, witness_program, Pre, sorted_prop, minimum_front_prop, membership_preservation_prop, Post_prop])

#print axioms witness_wrong

end CountingSort
