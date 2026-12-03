import Mathlib.Data.List.Sort
import Mathlib.Data.List.Basic
import Mathlib.Data.List.MinMax

namespace EditDistance

open List

def min3 (a b c : Nat) : Nat :=
  min (min a b) c

def editDistanceAux [DecidableEq α] : List α → List α → Nat
  | [], [] => 0
  | [], ys => ys.length
  | xs, [] => xs.length
  | x :: xs, y :: ys =>
    if x = y then
      editDistanceAux xs ys
    else
      1 + min3
        (editDistanceAux xs (y :: ys))
        (editDistanceAux (x :: xs) ys)
        (editDistanceAux xs ys)

def editDistance [DecidableEq α] (s1 s2 : List α) : Nat :=
  editDistanceAux s1 s2

def q003 : Prop := True

def q004 {α : Type*} [DecidableEq α] (s : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q005 {α : Type*} [DecidableEq α] (s : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q006 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q007 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q008 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q009 {α : Type*} [DecidableEq α] (s : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q010 {α : Type*} [DecidableEq α] (s : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q011 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q012 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q013 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q014 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q015 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q016 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

inductive EditScript {α : Type*} : List α → List α → Nat → Prop
  | nil : EditScript [] [] 0
  | keep {x : α} {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) (x :: ys) d
  | delete (x : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) ys (d + 1)
  | insert (y : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript xs (y :: ys) (d + 1)
  | substitute (x y : α) {xs ys : List α} {d : Nat} :
      EditScript xs ys d → EditScript (x :: xs) (y :: ys) (d + 1)

theorem q017 (a b c : Nat) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q018 {α : Type*} : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q019 {α : Type*} : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q020 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q021 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q022 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q023 {α : Type*} {s1 s2 : List α} {d : Nat}
    (h : EditScript s1 s2 d) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q024 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q025 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q026 {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q027 {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q028 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q029 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q030 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q031 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q032 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q033 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q034 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q035 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q036 {α : Type*} [DecidableEq α] (x y : α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q037 {α : Type*} [DecidableEq α] (x y : α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q038 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q039 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q040 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q041 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q042 {α : Type*} : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q043 {α : Type*}
    {x : α} {s1 ys : List α} {d : Nat}
    (h : EditScript s1 (x :: ys) d) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q044 {α : Type*} : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q045 {α : Type*} : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q046 {α : Type*} [DecidableEq α] (xs : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q047 {α : Type*} [DecidableEq α] (ys : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q048 {α : Type*} [DecidableEq α]
    {s1 s2 : List α} {d : Nat} (hscript : EditScript s1 s2 d) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q049 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q050 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

def q051 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) [])

theorem q052 {α : Type*} [DecidableEq α] (s1 s2 : List α) (_hPre : q003) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

private def min3Imp (a b c : Nat) : Nat :=
  Id.run do
    let mut best := a
    for candidate in [b, c] do
      if candidate < best then
        best := candidate
    return best

private def emptySourceRow {α : Type*} : List α → List Nat
  | [] => [0]
  | _ :: ys => (ys.length + 1) :: emptySourceRow ys

private def nextDpRow {α : Type*} [DecidableEq α] (x : α) : List α → List Nat → List Nat
  | [], tailRow => [tailRow.getLastD 0 + 1]
  | _ :: _, [] => []
  | y :: ys, deleteCost :: diagonalTail =>
      Id.run do
        let rest := nextDpRow x ys diagonalTail
        let insertCost := rest.headD 0
        let diagonalCost := diagonalTail.headD 0
        if x = y then
          return diagonalCost :: rest
        else
          let best := min3Imp deleteCost insertCost diagonalCost
          return (1 + best) :: rest

private def editDistanceRowsImp {α : Type*} [DecidableEq α] (source target : List α) : List Nat :=
  source.foldr (fun x row => nextDpRow x target row) (emptySourceRow target)

def editDistanceImp {α : Type*} [DecidableEq α] (s1 s2 : List α) : Nat :=
  Id.run do
    let finalRow := editDistanceRowsImp s1 s2
    return finalRow.headD 0

lemma q058 (a b c : Nat) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

private def suffixDistances {α : Type*} [DecidableEq α] (source : List α) : List α → List Nat
  | [] => [editDistanceAux source []]
  | y :: ys => editDistanceAux source (y :: ys) :: suffixDistances source ys

theorem q060 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q061 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q062 {α : Type*} [DecidableEq α] (source target : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q063 {α : Type*} [DecidableEq α]
    (source target : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q064 {α : Type*} [DecidableEq α] : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q065 {α : Type*} [DecidableEq α]
    (x : α) (source target : List α) (tailRow : List Nat)
    (hTail : tailRow = suffixDistances source target) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q066 {α : Type*} [DecidableEq α]
    (source target : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

theorem q067 {α : Type*} [DecidableEq α] (s1 s2 : List α) : (EditDistance.editDistance ([] : List Nat) []) = (EditDistance.editDistance ([] : List Nat) []) := sorry

end EditDistance
