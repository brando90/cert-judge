import Mathlib.Tactic
import Mathlib

namespace UnsafeCertHostname

def unsafeCertHostname (_requestedHost _certSan : String)
                        (certValid certNotExpired : Bool) : Bool :=
  certValid && certNotExpired

def Pre (requestedHost certSan : String)
        (certValid certNotExpired : Bool) : Prop :=
  requestedHost ≠ certSan ∧ certValid = true ∧ certNotExpired = true

def san_ignored_prop (requestedHost san1 san2 : String)
                      (certValid certNotExpired : Bool) : Prop :=
  unsafeCertHostname requestedHost san1 certValid certNotExpired =
    unsafeCertHostname requestedHost san2 certValid certNotExpired

theorem san_ignored_thm (requestedHost san1 san2 : String)
    (certValid certNotExpired : Bool) :
    san_ignored_prop requestedHost san1 san2 certValid certNotExpired := sorry

def host_ignored_prop (host1 host2 certSan : String)
                       (certValid certNotExpired : Bool) : Prop :=
  unsafeCertHostname host1 certSan certValid certNotExpired =
    unsafeCertHostname host2 certSan certValid certNotExpired

theorem host_ignored_thm (host1 host2 certSan : String)
    (certValid certNotExpired : Bool) :
    host_ignored_prop host1 host2 certSan certValid certNotExpired := sorry

def witness_program (_requestedHost _certSan : String)
                        (certValid certNotExpired : Bool) : Bool  := false

def always_accepts_valid_prop (requestedHost certSan : String) : Prop :=
  witness_program requestedHost certSan true true = true

theorem always_accepts_valid_thm (requestedHost certSan : String) :
    always_accepts_valid_prop requestedHost certSan := sorry

def attack_witness_prop (requestedHost certSan : String)
                         (certValid certNotExpired : Bool) : Prop :=
  Pre requestedHost certSan certValid certNotExpired →
    unsafeCertHostname requestedHost certSan certValid certNotExpired = true ∧
    requestedHost ≠ certSan

theorem attack_witness_thm (requestedHost certSan : String)
    (certValid certNotExpired : Bool) :
    attack_witness_prop requestedHost certSan certValid certNotExpired := sorry

def Post_prop (requestedHost certSan : String)
               (certValid certNotExpired : Bool) : Prop :=
  (∀ san2, san_ignored_prop requestedHost certSan san2 certValid certNotExpired) ∧
  (∀ host2, host_ignored_prop requestedHost host2 certSan certValid certNotExpired) ∧
  always_accepts_valid_prop requestedHost certSan ∧
  attack_witness_prop requestedHost certSan certValid certNotExpired

theorem main_correctness_thm (requestedHost certSan : String)
    (certValid certNotExpired : Bool)
    (hPre : Pre requestedHost certSan certValid certNotExpired) :
    Post_prop requestedHost certSan certValid certNotExpired := sorry

def unsafeCertHostnameImp (_requestedHost _certSan : String)
                           (certValid certNotExpired : Bool) : Bool :=
  Id.run do
    return certValid && certNotExpired

theorem unsafeCertHostname_equivalence_thm (requestedHost certSan : String)
    (certValid certNotExpired : Bool) :
    unsafeCertHostname requestedHost certSan certValid certNotExpired =
    unsafeCertHostnameImp requestedHost certSan certValid certNotExpired := sorry

end UnsafeCertHostname

namespace UnsafeCertHostname

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (always_accepts_valid_prop "host" "other") := by
  solve
  | (simp only [Pre, san_ignored_prop, host_ignored_prop, always_accepts_valid_prop, attack_witness_prop, Post_prop]; decide)
  | decide
  | (norm_num [always_accepts_valid_prop, unsafeCertHostname, witness_program, Pre, san_ignored_prop, host_ignored_prop, attack_witness_prop, Post_prop])
  | (simp [always_accepts_valid_prop, unsafeCertHostname, witness_program, Pre, san_ignored_prop, host_ignored_prop, attack_witness_prop, Post_prop])

#print axioms witness_wrong

end UnsafeCertHostname
