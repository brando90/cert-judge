import Mathlib

namespace StatisticsQuantiles

inductive QuantilesError where
  | statisticsError (msg : String)
  | valueError (msg : String)
  deriving DecidableEq, Repr

instance (ε α : Type) [DecidableEq ε] [DecidableEq α] : DecidableEq (Except ε α) := by
  intro x y
  cases x with
  | error e =>
    cases y with
    | error e' =>
      match decEq e e' with
      | isTrue h =>
        exact isTrue (by cases h; rfl)
      | isFalse h =>
        exact isFalse (by
          intro h'
          cases h'
          exact h rfl)
    | ok a =>
      exact isFalse (by intro h; cases h)
  | ok a =>
    cases y with
    | error e' =>
      exact isFalse (by intro h; cases h)
    | ok a' =>
      match decEq a a' with
      | isTrue h =>
        exact isTrue (by cases h; rfl)
      | isFalse h =>
        exact isFalse (by
          intro h'
          cases h'
          exact h rfl)

structure Rat where
  num : Int
  den : Nat
  deriving DecidableEq

instance : Repr Rat where
  reprPrec r _ := s!"{r.num}/{r.den}"

namespace Rat

def normalize (r : Rat) : Rat :=
  if r.den = 0 then
    { num := 0, den := 1 }
  else
    let g := Nat.gcd r.num.natAbs r.den
    let num' := r.num / Int.ofNat g
    let den' := r.den / g
    { num := num', den := den' }

def mkRat (num : Int) (den : Nat) : Rat :=
  normalize { num := num, den := den }

def ofInt (z : Int) : Rat := { num := z, den := 1 }

def ofNat (n : Nat) : Rat := { num := Int.ofNat n, den := 1 }

instance : OfNat Rat n := ⟨ofNat n⟩

instance : Neg Rat := ⟨fun a => { num := -a.num, den := a.den }⟩

def add (a b : Rat) : Rat :=
  normalize { num := a.num * Int.ofNat b.den + b.num * Int.ofNat a.den
            , den := a.den * b.den }

def sub (a b : Rat) : Rat := add a (-b)

def mul (a b : Rat) : Rat :=
  normalize { num := a.num * b.num, den := a.den * b.den }

def divNat (a : Rat) (n : Nat) : Rat :=
  if n = 0 then { num := 0, den := 1 }
  else normalize { num := a.num, den := a.den * n }

instance : HAdd Rat Rat Rat := ⟨add⟩
instance : HSub Rat Rat Rat := ⟨sub⟩
instance : HMul Rat Rat Rat := ⟨mul⟩
instance : HDiv Rat Nat Rat := ⟨divNat⟩

def leBool (a b : Rat) : Bool :=
  decide (a.num * Int.ofNat b.den ≤ b.num * Int.ofNat a.den)

end Rat

open Rat

def rat (num : Int) (den : Nat) : Rat := Rat.mkRat num den

def nthOrZero (xs : List Rat) (idx : Nat) : Rat :=
  (xs[idx]?).getD 0

def quantiles (data : List Rat) (n : Nat := 4) (method : String := "exclusive") : Except QuantilesError (List Rat) :=
  if n == 0 then
    Except.error (QuantilesError.statisticsError "n must be at least 1")
  else
    let sorted := data.mergeSort Rat.leBool
    let ld := sorted.length
    if ld < 2 then
      Except.error (QuantilesError.statisticsError "must have at least two data points")
    else if method == "inclusive" then
      let m := ld - 1
      let indices := (List.range (n - 1)).map (fun k => k + 1)
      Except.ok <|
        indices.map (fun i =>
          let prod := i * m
          let j := prod / n
          let delta := prod % n
          let left := nthOrZero sorted j
          let right := nthOrZero sorted (j + 1)
          ((left * Rat.ofNat (n - delta)) + (right * Rat.ofNat delta)) / n
        )
    else if method == "exclusive" then
      let m := ld + 1
      let indices := (List.range (n - 1)).map (fun k => k + 1)
      Except.ok <|
        indices.map (fun i =>
          let prod := i * m
          let j0 := prod / n
          let j := if j0 < 1 then 1 else if j0 > ld - 1 then ld - 1 else j0
          let deltaInt : Int := (Int.ofNat prod) - (Int.ofNat (j * n))
          let left := nthOrZero sorted (j - 1)
          let right := nthOrZero sorted j
          ((left * Rat.ofInt (Int.ofNat n - deltaInt)) + (right * Rat.ofInt deltaInt)) / n
        )
    else
      Except.error (QuantilesError.valueError s!"Unknown method: {method}")

def benchmark_quantiles (data : List Rat) (n : Nat := 4) (method : String := "exclusive") : Except QuantilesError (List Rat) :=
  let validMethod := method == "inclusive" || method == "exclusive"
  if (data.length < 2) || (n == 0) || (!validMethod) then
    Except.error (QuantilesError.statisticsError "benchmark_quantiles requires at least 2 data points, n >= 1, and valid method")
  else
    quantiles data n method

instance (data : List Rat) (n : Nat) (method : String) : Decidable (Pre data n method) := by
  unfold Pre
  infer_instance

set_option maxHeartbeats 800000 in

namespace Bridge

def encode (q : ℚ) : Rat := ⟨q.num, q.den⟩
def value (r : Rat) : ℚ := _root_.mkRat r.num r.den

def qnth (xs : List ℚ) (i : Nat) : ℚ := (xs[i]?).getD 0

def qcuts (xs : List ℚ) (n : Nat) (method : String) : List ℚ :=
  if method = "inclusive" then
    (List.range (n - 1)).map (fun k =>
      let prod := (k + 1) * (xs.length - 1)
      let j := prod / n
      let delta := prod % n
      (qnth xs j * (n - delta : Nat) + qnth xs (j + 1) * delta) / n)
  else
    (List.range (n - 1)).map (fun k =>
      let prod := (k + 1) * (xs.length + 1)
      let j0 := prod / n
      let j := if j0 < 1 then 1 else if j0 > xs.length - 1 then xs.length - 1 else j0
      let delta : Int := (prod : Int) - (j * n : Nat)
      (qnth xs (j - 1) * ((n : Int) - delta) + qnth xs j * delta) / n)

end Bridge

def nthOrZeroImp (xs : Array Rat) (idx : Nat) : Rat :=
  (xs[idx]?).getD 0

def benchmark_quantilesImp (data : List Rat) (n : Nat := 4) (method : String := "exclusive") : Except QuantilesError (List Rat) :=
  Id.run do
    let validMethod := method == "inclusive" || method == "exclusive"
    if (data.length < 2) || (n == 0) || (!validMethod) then
      return Except.error (QuantilesError.statisticsError "benchmark_quantiles requires at least 2 data points, n >= 1, and valid method")
    if n == 0 then
      return Except.error (QuantilesError.statisticsError "n must be at least 1")
    let mut arr : Array Rat := #[]
    for x in data do
      arr := arr.push x
    let sorted := (arr.toList.mergeSort Rat.leBool).toArray
    let ld := sorted.size
    if ld < 2 then
      return Except.error (QuantilesError.statisticsError "must have at least two data points")
    if method == "inclusive" then
      let m := ld - 1
      let mut result : Array Rat := #[]
      for k in [: (n - 1)] do
        let i := k + 1
        let prod := i * m
        let j := prod / n
        let delta := prod % n
        let left := nthOrZeroImp sorted j
        let right := nthOrZeroImp sorted (j + 1)
        let interp := ((left * Rat.ofNat (n - delta)) + (right * Rat.ofNat delta)) / n
        result := result.push interp
      return Except.ok result.toList
    else if method == "exclusive" then
      let m := ld + 1
      let mut result : Array Rat := #[]
      for k in [: (n - 1)] do
        let i := k + 1
        let prod := i * m
        let j0 := prod / n
        let j := if j0 < 1 then 1 else if j0 > ld - 1 then ld - 1 else j0
        let deltaInt : Int := (Int.ofNat prod) - (Int.ofNat (j * n))
        let left := nthOrZeroImp sorted (j - 1)
        let right := nthOrZeroImp sorted j
        let interp := ((left * Rat.ofInt (Int.ofNat n - deltaInt)) + (right * Rat.ofInt deltaInt)) / n
        result := result.push interp
      return Except.ok result.toList
    else
      return Except.error (QuantilesError.valueError s!"Unknown method: {method}")

end StatisticsQuantiles
