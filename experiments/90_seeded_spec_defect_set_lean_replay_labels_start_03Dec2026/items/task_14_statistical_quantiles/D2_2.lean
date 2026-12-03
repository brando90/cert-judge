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

def q013 (data : List Rat) (n : Nat) (method : String) : Prop :=
  data.length ≥ 2 ∧ 1 ≤ n ∧ (method = "inclusive" ∨ method = "exclusive")

instance (data : List Rat) (n : Nat) (method : String) : Decidable (q013 data n method) := by
  unfold q013
  infer_instance

def q014 (data : List Rat) (n : Nat) (method : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 data n method →
    ∃ xs, benchmark_quantiles data n method = Except.ok xs ∧ xs.length = n - 1)

set_option maxHeartbeats 800000 in

theorem q015 (data : List Rat) (n : Nat) (method : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q014 data n method) := sorry

namespace Bridge

def encode (q : ℚ) : Rat := ⟨q.num, q.den⟩
def value (r : Rat) : ℚ := _root_.mkRat r.num r.den

theorem q018 (r : Rat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (Rat.normalize r = encode (value r)) := sorry

theorem q019 (q : ℚ) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (value (encode q) = q) := sorry

theorem q020 (a b : Rat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a * b = encode (value a * value b)) := sorry

theorem q021 (a b : Rat) (ha : a.den ≠ 0) (hb : b.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a + b = encode (value a + value b)) := sorry

theorem q022 (q : ℚ) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((encode q).den ≠ 0) := sorry
theorem q023 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (value (0 : Rat) = 0) := sorry
theorem q024 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (value (Rat.ofNat n) = (n : ℚ)) := sorry
theorem q025 (n : Int) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (value (Rat.ofInt n) = (n : ℚ)) := sorry

theorem q026 (a : Rat) (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a / n = encode (value a / (n : ℚ))) := sorry

theorem q027 (a b : Rat) (ha : a.den ≠ 0) (hb : b.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (Rat.leBool a b = decide (value a ≤ value b)) := sorry

theorem q028 (a b : Rat) (u v : Int) (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (((a * Rat.ofInt u) + (b * Rat.ofInt v)) / n =
      encode ((value a * (u : ℚ) + value b * (v : ℚ)) / (n : ℚ))) := sorry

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

theorem q031 (xs : List Rat) (i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (value (nthOrZero xs i) = qnth (xs.map value) i) := sorry

theorem q032 (xs : List Rat) (h : ∀ x ∈ xs, x.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((xs.mergeSort Rat.leBool).map value =
      (xs.map value).mergeSort (fun a b => decide (a ≤ b))) := sorry

theorem q033 (a b : Rat) (u v n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (((a * Rat.ofNat u) + (b * Rat.ofNat v)) / n =
      encode ((value a * (u : ℚ) + value b * (v : ℚ)) / (n : ℚ))) := sorry

theorem q034 (xs : List Rat) (n : Nat) (method : String)
    (hp : q013 xs n method) (hv : ∀ x ∈ xs, x.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles xs n method =
      Except.ok ((qcuts ((xs.map value).mergeSort (fun a b => decide (a ≤ b))) n method).map encode)) := sorry

theorem q035 (xs ys : List ℚ) (h : xs.Perm ys) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (xs.mergeSort (fun a b => decide (a ≤ b)) = ys.mergeSort (fun a b => decide (a ≤ b))) := sorry

theorem q036 (xs : List ℚ) (c : ℚ) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((xs.map (· + c)).mergeSort (fun a b => decide (a ≤ b)) =
      (xs.mergeSort (fun a b => decide (a ≤ b))).map (· + c)) := sorry

theorem q037 (xs : List ℚ) (c : ℚ) (i : Nat) (hi : i < xs.length) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (qnth (xs.map (· + c)) i = qnth xs i + c) := sorry

theorem q038 (xs : List ℚ) (c u v : ℚ) (i j n : Nat)
    (hi : i < xs.length) (hj : j < xs.length) (hn : n ≠ 0) (hsum : u + v = n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((qnth (xs.map (· + c)) i * u + qnth (xs.map (· + c)) j * v) / (n : ℚ) =
      (qnth xs i * u + qnth xs j * v) / (n : ℚ) + c) := sorry

theorem q039 (xs : List ℚ) (n : Nat) (method : String) (c : ℚ)
    (hl : 2 ≤ xs.length) (hn : 1 ≤ n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (qcuts (xs.map (· + c)) n method = (qcuts xs n method).map (· + c)) := sorry

theorem q040 (data : List Rat) (n : Nat) (method : String)
    (hp : q013 data n method) (hv : ∀ x ∈ data, x.den ≠ 0)
    (perm : List Rat) (hperm : perm.Perm data) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles perm n method = benchmark_quantiles data n method) := sorry

theorem q041 (data : List Rat) (n : Nat) (method : String) (c : Rat)
    (hp : q013 data n method) (hv : ∀ x ∈ data, x.den ≠ 0) (hc : c.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles (data.map (fun x => x + c)) n method =
      (benchmark_quantiles data n method).map (fun xs => xs.map (fun x => x + c))) := sorry

theorem q042 (a c : Rat) (hc : c.den = 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (a + c = 0) := sorry

theorem q043 (m i : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (qnth (List.replicate m (0 : ℚ)) i = 0) := sorry

theorem q044 (m n : Nat) (method : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (qcuts (List.replicate m (0 : ℚ)) n method = List.replicate (n - 1) 0) := sorry

theorem q045 (xs : List ℚ) (n : Nat) (method : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((qcuts xs n method).length = n - 1) := sorry

theorem q046 (data : List Rat) (n : Nat) (method : String) (c : Rat)
    (hp : q013 data n method) (hv : ∀ x ∈ data, x.den ≠ 0) (hc : c.den = 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles (data.map (fun x => x + c)) n method =
      (benchmark_quantiles data n method).map (fun xs => xs.map (fun x => x + c))) := sorry

theorem q047 (data : List Rat) (n : Nat) (method : String) (c : Rat)
    (hp : q013 data n method) (hv : ∀ x ∈ data, x.den ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles (data.map (fun x => x + c)) n method =
      (benchmark_quantiles data n method).map (fun xs => xs.map (fun x => x + c))) := sorry

end Bridge

def q048 (data : List Rat) (n : Nat) (method : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 data n method →
    (∀ x ∈ data, x.den ≠ 0) →
    ∀ perm, List.Perm perm data → benchmark_quantiles perm n method = benchmark_quantiles data n method)

theorem q049 (data : List Rat) (n : Nat) (method : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q048 data n method) := sorry

def q050 (data : List Rat) (n : Nat) (method : String) (c : Rat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 data n method →
    (∀ x ∈ data, x.den ≠ 0) →
    benchmark_quantiles (data.map (fun x => x + c)) n method =
      (benchmark_quantiles data n method).map (fun xs => xs.map (fun x => x + c)))

theorem q051 (data : List Rat) (n : Nat) (method : String) (c : Rat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q050 data n method c) := sorry

def q052 (data : List Rat) (n : Nat) (method : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q014 data n method) ∧
  (q048 data n method) ∧
  (∀ c, q050 data n method c))

theorem q053 (data : List Rat) (n : Nat) (method : String) (hPre : q013 data n method) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q052 data n method) := sorry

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
        let q028 := ((left * Rat.ofNat (n - delta)) + (right * Rat.ofNat delta)) / n
        result := result.push q028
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
        let q028 := ((left * Rat.ofInt (Int.ofNat n - deltaInt)) + (right * Rat.ofInt deltaInt)) / n
        result := result.push q028
      return Except.ok result.toList
    else
      return Except.error (QuantilesError.valueError s!"Unknown method: {method}")

theorem q056 (data : List Rat) (n : Nat) (method : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (benchmark_quantiles data n method = benchmark_quantilesImp data n method) := sorry

end StatisticsQuantiles
