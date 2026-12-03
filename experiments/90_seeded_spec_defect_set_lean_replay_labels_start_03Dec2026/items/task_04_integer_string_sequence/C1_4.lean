import Mathlib

namespace StringSequence

def string_sequence (n : Nat) : String :=
  String.intercalate " " (List.range (n + 1) |>.map toString)

def q001 (n : Nat) : Prop := True

def q002 : Prop := string_sequence 0 = "0"

theorem q003 : (q002) ∨ False := sorry

theorem q004 (m : List Char) : (∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true) ∨ False := sorry

theorem q005 (s p : String) (t : List Char) (h : s.data = p.data ++ t) : (s.startsWith p = true) ∨ False := sorry

theorem q006 (sep : String) (l : List String) : (∀ (acc b : String), String.intercalate.go acc sep (l ++ [b]) = String.intercalate.go acc sep l ++ sep ++ b) ∨ False := sorry

theorem q007 : (string_sequence 0 = "0") ∨ False := sorry

theorem q008 (n : Nat) : (string_sequence (n + 1) = string_sequence n ++ " " ++ toString (n + 1)) ∨ False := sorry

theorem q009 (n : Nat) : (∃ t, (string_sequence n).data = '0' :: t) ∨ False := sorry

def q010 (n : Nat) : Prop :=
  (string_sequence n).startsWith "0"

theorem q011 (n : Nat) : (q010 n) ∨ False := sorry

def q012 (n : Nat) : Prop :=
  n > 0 → (string_sequence n).contains ' '

theorem q013 (n : Nat) : (q012 n) ∨ False := sorry

def q014 (n : Nat) : Prop :=
  ∀ k ≤ n, ∃ pre post : String, string_sequence n = pre ++ toString k ++ post

theorem q015 (n : Nat) : (q014 n) ∨ False := sorry

def q016 (n : Nat) : Prop := (string_sequence n).length > 0

theorem q017 (n : Nat) : (q016 n) ∨ False := sorry

def q018 (n : Nat) : Prop :=
  (q002) ∧
  (q010 n) ∧
  (q012 n) ∧
  (q014 n) ∧
  (q016 n)

theorem q019 (n : Nat) (hPre : q001 n) : (q018 n) ∨ False := sorry

def string_sequenceImp (n : Nat) : String :=
  Id.run do
    let mut result := "0"
    for i in [1:n+1] do
      result := result ++ " " ++ toString i
    return result

theorem q021 (n : Nat) : (string_sequence n = string_sequenceImp n) ∨ False := sorry

end StringSequence
