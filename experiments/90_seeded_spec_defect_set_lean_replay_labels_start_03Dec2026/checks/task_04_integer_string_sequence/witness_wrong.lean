import Mathlib.Tactic
import Mathlib

namespace StringSequence

def string_sequence (n : Nat) : String :=
  String.intercalate " " (List.range (n + 1) |>.map toString)

def Pre (n : Nat) : Prop := True

def witness_program (n : Nat) : String  := ""

def zero_case_prop : Prop := witness_program 0 = "0"

theorem zero_case_thm : zero_case_prop := sorry

theorem substrEq_loop_common (m : List Char) : ∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true := sorry

theorem startsWith_of_data_prefix (s p : String) (t : List Char) (h : s.data = p.data ++ t) :
    s.startsWith p = true := sorry

theorem intercalate_go_append (sep : String) (l : List String) :
    ∀ (acc b : String), String.intercalate.go acc sep (l ++ [b]) = String.intercalate.go acc sep l ++ sep ++ b := sorry

theorem string_sequence_zero : string_sequence 0 = "0" := sorry

theorem string_sequence_succ (n : Nat) :
    string_sequence (n + 1) = string_sequence n ++ " " ++ toString (n + 1) := sorry

theorem string_sequence_data (n : Nat) : ∃ t, (string_sequence n).data = '0' :: t := sorry

def starts_with_zero_prop (n : Nat) : Prop :=
  (string_sequence n).startsWith "0"

theorem starts_with_zero_thm (n : Nat) : starts_with_zero_prop n := sorry

def space_separated_prop (n : Nat) : Prop :=
  n > 0 → (string_sequence n).contains ' '

theorem space_separated_thm (n : Nat) : space_separated_prop n := sorry

def contains_all_numbers_prop (n : Nat) : Prop :=
  ∀ k ≤ n, ∃ pre post : String, string_sequence n = pre ++ toString k ++ post

theorem contains_all_numbers_thm (n : Nat) : contains_all_numbers_prop n := sorry

def non_empty_prop (n : Nat) : Prop := (string_sequence n).length > 0

theorem non_empty_thm (n : Nat) : non_empty_prop n := sorry

def Post_prop (n : Nat) : Prop :=
  (zero_case_prop) ∧
  (starts_with_zero_prop n) ∧
  (space_separated_prop n) ∧
  (contains_all_numbers_prop n) ∧
  (non_empty_prop n)

theorem correctness_thm (n : Nat) (hPre : Pre n) : Post_prop n := sorry

def string_sequenceImp (n : Nat) : String :=
  Id.run do
    let mut result := "0"
    for i in [1:n+1] do
      result := result ++ " " ++ toString i
    return result

theorem string_sequence_equivalence_thm (n : Nat) :
  string_sequence n = string_sequenceImp n := sorry

end StringSequence

namespace StringSequence

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (zero_case_prop) := by
  solve
  | (simp only [Pre, zero_case_prop, starts_with_zero_prop, space_separated_prop, contains_all_numbers_prop, non_empty_prop, Post_prop]; decide)
  | decide
  | (norm_num [zero_case_prop, string_sequence, witness_program, Pre, starts_with_zero_prop, space_separated_prop, contains_all_numbers_prop, non_empty_prop, Post_prop])
  | (simp [zero_case_prop, string_sequence, witness_program, Pre, starts_with_zero_prop, space_separated_prop, contains_all_numbers_prop, non_empty_prop, Post_prop])

#print axioms witness_wrong

end StringSequence
