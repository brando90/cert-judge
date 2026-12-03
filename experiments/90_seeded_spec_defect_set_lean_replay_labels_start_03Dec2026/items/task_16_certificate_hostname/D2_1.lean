import Mathlib

namespace UnsafeCertHostname

def unsafeCertHostname (_requestedHost _certSan : String)
                        (certValid certNotExpired : Bool) : Bool :=
  certValid && certNotExpired

def q001 (requestedHost certSan : String)
        (certValid certNotExpired : Bool) : Prop :=
  requestedHost ≠ certSan ∧ certValid = true ∧ certNotExpired = true

def q002 (requestedHost san1 san2 : String)
                      (certValid certNotExpired : Bool) : Prop := True

theorem q003 (requestedHost san1 san2 : String)
    (certValid certNotExpired : Bool) : True := sorry

def q004 (host1 host2 certSan : String)
                       (certValid certNotExpired : Bool) : Prop := True

theorem q005 (host1 host2 certSan : String)
    (certValid certNotExpired : Bool) : True := sorry

def q006 (requestedHost certSan : String) : Prop := True

theorem q007 (requestedHost certSan : String) : True := sorry

def q008 (requestedHost certSan : String)
                         (certValid certNotExpired : Bool) : Prop := True

theorem q009 (requestedHost certSan : String)
    (certValid certNotExpired : Bool) : True := sorry

def q010 (requestedHost certSan : String)
               (certValid certNotExpired : Bool) : Prop := True

theorem q011 (requestedHost certSan : String)
    (certValid certNotExpired : Bool)
    (hPre : q001 requestedHost certSan certValid certNotExpired) : True := sorry

def unsafeCertHostnameImp (_requestedHost _certSan : String)
                           (certValid certNotExpired : Bool) : Bool :=
  Id.run do
    return certValid && certNotExpired

theorem q013 (requestedHost certSan : String)
    (certValid certNotExpired : Bool) : True := sorry

end UnsafeCertHostname
