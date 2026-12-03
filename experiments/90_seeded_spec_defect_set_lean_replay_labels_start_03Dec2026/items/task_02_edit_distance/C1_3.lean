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

def q004 {α : Type*} [DecidableEq α] (s : List α) : Prop := editDistance s s = 0

theorem q005 {α : Type*} [DecidableEq α] (s : List α) : ¬ (False ∨ ¬ (q004 s)) := sorry

def q006 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop := editDistance s1 s2 = editDistance s2 s1

theorem q007 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (s1 s2 : List α), editDistanceAux s1 s2 = editDistanceAux s2 s1)) := sorry

theorem q008 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q006 s1 s2)) := sorry

def q009 {α : Type*} [DecidableEq α] (s : List α) : Prop := editDistance [] s = s.length ∧ editDistance s [] = s.length

theorem q010 {α : Type*} [DecidableEq α] (s : List α) : ¬ (False ∨ ¬ (q009 s)) := sorry

def q011 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  editDistance s1 s2 = 0 ↔ s1 = s2

theorem q012 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (s1 s2 : List α), editDistanceAux s1 s2 = 0 ↔ s1 = s2)) := sorry

theorem q013 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q011 s1 s2)) := sorry

def q014 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  editDistance s1 s2 ≤ s1.length + s2.length

theorem q015 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (s1 s2 : List α), editDistanceAux s1 s2 ≤ s1.length + s2.length)) := sorry

theorem q016 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q014 s1 s2)) := sorry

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

theorem q017 (a b c : Nat) : ¬ (False ∨ ¬ (min3 a b c = a ∨ min3 a b c = b ∨ min3 a b c = c)) := sorry

theorem q018 {α : Type*} : ¬ (False ∨ ¬ (∀ xs : List α, EditScript xs [] xs.length)) := sorry

theorem q019 {α : Type*} : ¬ (False ∨ ¬ (∀ ys : List α, EditScript [] ys ys.length)) := sorry

theorem q020 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (s1 s2 : List α), EditScript s1 s2 (editDistanceAux s1 s2))) := sorry

def q021 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  EditScript s1 s2 (editDistance s1 s2)

theorem q022 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q021 s1 s2)) := sorry

theorem q023 {α : Type*} {s1 s2 : List α} {d : Nat}
    (h : EditScript s1 s2 d) : ¬ (False ∨ ¬ (s1.length ≤ s2.length + d ∧ s2.length ≤ s1.length + d)) := sorry

def q024 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  s1.length ≤ s2.length + editDistance s1 s2 ∧
  s2.length ≤ s1.length + editDistance s1 s2

theorem q025 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q024 s1 s2)) := sorry

def q026 {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) : Prop :=
  editDistance (x :: xs) (x :: ys) = editDistance xs ys

theorem q027 {α : Type*} [DecidableEq α]
    (x : α) (xs ys : List α) : ¬ (False ∨ ¬ (q026 x xs ys)) := sorry

def q028 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y →
    editDistance (x :: xs) (y :: ys) =
      1 + min3
        (editDistance xs (y :: ys))
        (editDistance (x :: xs) ys)
        (editDistance xs ys)

theorem q029 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : ¬ (False ∨ ¬ (q028 x y xs ys)) := sorry

def q030 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance xs ys + 1

theorem q031 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : ¬ (False ∨ ¬ (q030 x y xs ys)) := sorry

def q032 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance xs (y :: ys) + 1

theorem q033 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : ¬ (False ∨ ¬ (q032 x y xs ys)) := sorry

def q034 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : Prop :=
  x ≠ y → editDistance (x :: xs) (y :: ys) ≤ editDistance (x :: xs) ys + 1

theorem q035 {α : Type*} [DecidableEq α]
    (x y : α) (xs ys : List α) : ¬ (False ∨ ¬ (q034 x y xs ys)) := sorry

def q036 {α : Type*} [DecidableEq α] (x y : α) : Prop :=
  editDistance [x] [y] = if x = y then 0 else 1

theorem q037 {α : Type*} [DecidableEq α] (x y : α) : ¬ (False ∨ ¬ (q036 x y)) := sorry

def q038 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop :=
  editDistance xs (x :: xs) = 1

theorem q039 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : ¬ (False ∨ ¬ (q038 x xs)) := sorry

def q040 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : Prop :=
  editDistance (x :: xs) xs = 1

theorem q041 {α : Type*} [DecidableEq α] (x : α) (xs : List α) : ¬ (False ∨ ¬ (q040 x xs)) := sorry

theorem q042 {α : Type*} : ¬ (False ∨ ¬ (∀ {s1 s2 : List α} {d : Nat},
      EditScript s1 s2 d →
      ∀ {x : α} {ys : List α}, s2 = x :: ys →
        ∃ d', d' ≤ d + 1 ∧ EditScript s1 ys d')) := sorry

theorem q043 {α : Type*}
    {x : α} {s1 ys : List α} {d : Nat}
    (h : EditScript s1 (x :: ys) d) : ¬ (False ∨ ¬ (∃ d', d' ≤ d + 1 ∧ EditScript s1 ys d')) := sorry

theorem q044 {α : Type*} : ¬ (False ∨ ¬ (∀ {s1 s2 : List α} {d : Nat},
      EditScript s1 s2 d →
      ∀ {x : α} {xs : List α}, s1 = x :: xs →
        ∃ d', d' ≤ d + 1 ∧ EditScript xs s2 d')) := sorry

theorem q045 {α : Type*} : ¬ (False ∨ ¬ (∀ {x : α} {xs s2 : List α} {d : Nat},
      EditScript (x :: xs) s2 d →
        ∃ d', d' ≤ d + 1 ∧ EditScript xs s2 d')) := sorry

theorem q046 {α : Type*} [DecidableEq α] (xs : List α) : ¬ (False ∨ ¬ (editDistance xs [] = xs.length)) := sorry

theorem q047 {α : Type*} [DecidableEq α] (ys : List α) : ¬ (False ∨ ¬ (editDistance [] ys = ys.length)) := sorry

theorem q048 {α : Type*} [DecidableEq α]
    {s1 s2 : List α} {d : Nat} (hscript : EditScript s1 s2 d) : ¬ (False ∨ ¬ (editDistance s1 s2 ≤ d)) := sorry

def q049 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  ∀ {d : Nat}, EditScript s1 s2 d → editDistance s1 s2 ≤ d

theorem q050 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (q049 s1 s2)) := sorry

def q051 {α : Type*} [DecidableEq α] (s1 s2 : List α) : Prop :=
  (q004 s1) ∧
  (q006 s1 s2) ∧
  (q009 s1) ∧
  (q011 s1 s2) ∧
  (q014 s1 s2) ∧
  (q021 s1 s2) ∧
  (q024 s1 s2) ∧
  (q049 s1 s2) ∧
  (∀ (x : α) (xs ys : List α), q026 x xs ys) ∧
  (∀ (x y : α) (xs ys : List α), q028 x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), q030 x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), q032 x y xs ys) ∧
  (∀ (x y : α) (xs ys : List α), q034 x y xs ys) ∧
  (∀ x y : α, q036 x y) ∧
  (∀ (x : α) (xs : List α), q038 x xs) ∧
  (∀ (x : α) (xs : List α), q040 x xs)

theorem q052 {α : Type*} [DecidableEq α] (s1 s2 : List α) (_hPre : q003) : ¬ (False ∨ ¬ (q051 s1 s2)) := sorry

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

lemma q058 (a b c : Nat) : ¬ (False ∨ ¬ (min3Imp a b c = min3 a b c)) := sorry

private def suffixDistances {α : Type*} [DecidableEq α] (source : List α) : List α → List Nat
  | [] => [editDistanceAux source []]
  | y :: ys => editDistanceAux source (y :: ys) :: suffixDistances source ys

theorem q060 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (source : List α), editDistanceAux source [] = source.length)) := sorry

theorem q061 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (target : List α), editDistanceAux ([] : List α) target = target.length)) := sorry

theorem q062 {α : Type*} [DecidableEq α] (source target : List α) : ¬ (False ∨ ¬ ((suffixDistances source target).headD 0 = editDistanceAux source target)) := sorry

theorem q063 {α : Type*} [DecidableEq α]
    (source target : List α) : ¬ (False ∨ ¬ ((suffixDistances source target).head?.getD 0 = editDistanceAux source target)) := sorry

theorem q064 {α : Type*} [DecidableEq α] : ¬ (False ∨ ¬ (∀ (target : List α), emptySourceRow target = suffixDistances ([] : List α) target)) := sorry

theorem q065 {α : Type*} [DecidableEq α]
    (x : α) (source target : List α) (tailRow : List Nat)
    (hTail : tailRow = suffixDistances source target) : ¬ (False ∨ ¬ (nextDpRow x target tailRow = suffixDistances (x :: source) target)) := sorry

theorem q066 {α : Type*} [DecidableEq α]
    (source target : List α) : ¬ (False ∨ ¬ (editDistanceRowsImp source target = suffixDistances source target)) := sorry

theorem q067 {α : Type*} [DecidableEq α] (s1 s2 : List α) : ¬ (False ∨ ¬ (editDistance s1 s2 = editDistanceImp s1 s2)) := sorry

end EditDistance
