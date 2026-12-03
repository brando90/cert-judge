import Mathlib.Tactic
import Mathlib

namespace DuplicateChars

def duplicateChars (s : String) : String :=

  String.mk <| s.data.foldr (fun c acc => c :: c :: acc) []

def Pre (_ : String) : Prop := True

def empty_string_prop : Prop := duplicateChars "" = ""

theorem empty_string_thm : empty_string_prop := sorry

def double_length_prop (s : String) : Prop :=
  (duplicateChars s).length = 2 * s.length

theorem foldr_dup_length (l : List Char) :
    (l.foldr (fun c acc => c :: c :: acc) []).length = 2 * l.length := sorry

theorem double_length_thm (s : String) : double_length_prop s := sorry

def witness_program (s : String) : String  := ""

def single_char_prop (c : Char) : Prop :=
  witness_program (String.mk [c]) = String.mk [c, c]

theorem single_char_thm (c : Char) : single_char_prop c := sorry

def char_preservation_prop (s : String) : Prop :=
  ∀ c ∈ s.data, c ∈ (duplicateChars s).data

theorem mem_foldr_dup (c : Char) (l : List Char) :
    c ∈ l → c ∈ l.foldr (fun c acc => c :: c :: acc) [] := sorry

theorem char_preservation_thm (s : String) : char_preservation_prop s := sorry

def even_length_prop (s : String) : Prop :=
  (duplicateChars s).length % 2 = 0

theorem even_length_thm (s : String) : even_length_prop s := sorry

def Post_prop (s : String) : Prop :=
  (empty_string_prop) ∧
  (double_length_prop s) ∧
  (∀ c, single_char_prop c) ∧
  (char_preservation_prop s) ∧
  (even_length_prop s)

theorem correctness_thm (s : String) (hPre : Pre s) : Post_prop s := sorry

def duplicateCharsImp (s : String) : String :=
  Id.run do
    let mut out := ""
    for c in s.data do
      out := out.push c
      out := out.push c
    return out

theorem dup_foldr_eq_foldl_push (cs : List Char) :
    String.mk (cs.foldr (fun c acc => c :: c :: acc) []) =
    cs.foldl (fun out c => (out.push c).push c) "" := sorry

theorem duplicateChars_equivalence_thm (s : String) :
  duplicateChars s = duplicateCharsImp s := sorry

end DuplicateChars

namespace DuplicateChars

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (single_char_prop 'a') := by
  solve
  | (simp only [Pre, empty_string_prop, double_length_prop, single_char_prop, char_preservation_prop, even_length_prop, Post_prop]; decide)
  | decide
  | (norm_num [single_char_prop, duplicateChars, witness_program, Pre, empty_string_prop, double_length_prop, char_preservation_prop, even_length_prop, Post_prop])
  | (simp [single_char_prop, duplicateChars, witness_program, Pre, empty_string_prop, double_length_prop, char_preservation_prop, even_length_prop, Post_prop])

#print axioms witness_wrong

end DuplicateChars
