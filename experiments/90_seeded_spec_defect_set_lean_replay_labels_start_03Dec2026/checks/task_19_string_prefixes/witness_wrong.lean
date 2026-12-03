import Mathlib.Tactic
import Mathlib

namespace AllPrefixes

def allPrefixes (s : String) : List String :=
  (List.range s.length).map (fun i => s.take (i + 1))

def Pre (s : String) : Prop := True

def empty_string_prop : Prop := allPrefixes "" = []

theorem empty_string_thm : empty_string_prop := sorry

def witness_program (s : String) : List String  := []

def length_prop (s : String) : Prop :=
  (witness_program s).length = s.length

theorem length_thm (s : String) : length_prop s := sorry

def last_prefix_prop (s : String) : Prop :=
  s.length > 0 → (allPrefixes s).getLast? = some s

theorem last_prefix_thm (s : String) : last_prefix_prop s := sorry

def increasing_length_prop (s : String) : Prop :=
  ∀ i, i < (allPrefixes s).length →
    ((allPrefixes s)[i]!).length = i + 1

theorem increasing_length_thm (s : String) : increasing_length_prop s := sorry

def prefix_prop (s : String) : Prop :=
  ∀ p ∈ allPrefixes s, s.startsWith p

theorem substrEq_loop_common (m : List Char) : ∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true := sorry

theorem startsWith_of_data_prefix (s p : String) (t : List Char) (h : s.data = p.data ++ t) :
    s.startsWith p = true := sorry

theorem prefix_thm (s : String) : prefix_prop s := sorry

def Post_prop (s : String) : Prop :=
  (empty_string_prop) ∧
  (length_prop s) ∧
  (last_prefix_prop s) ∧
  (increasing_length_prop s) ∧
  (prefix_prop s)

theorem correctness_thm (s : String) (hPre : Pre s) : Post_prop s := sorry

def allPrefixesImp (s : String) : List String :=
  Id.run do
    let mut result : List String := []
    for i in [:s.length] do
      result := result ++ [s.take (i + 1)]
    return result

theorem allPrefixes_equivalence_thm (s : String) :
  allPrefixes s = allPrefixesImp s := sorry

end AllPrefixes

namespace AllPrefixes

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (length_prop "a") := by
  solve
  | (simp only [Pre, empty_string_prop, length_prop, last_prefix_prop, increasing_length_prop, prefix_prop, Post_prop]; decide)
  | decide
  | (norm_num [length_prop, allPrefixes, witness_program, Pre, empty_string_prop, last_prefix_prop, increasing_length_prop, prefix_prop, Post_prop])
  | (simp [length_prop, allPrefixes, witness_program, Pre, empty_string_prop, last_prefix_prop, increasing_length_prop, prefix_prop, Post_prop])

#print axioms witness_wrong

end AllPrefixes
