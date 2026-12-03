import Mathlib

namespace UnsafeCertHostname

def unsafeCertHostname (_requestedHost _certSan : String)
                        (certValid certNotExpired : Bool) : Bool :=
  certValid && certNotExpired

def unsafeCertHostnameImp (_requestedHost _certSan : String)
                           (certValid certNotExpired : Bool) : Bool :=
  Id.run do
    return certValid && certNotExpired

end UnsafeCertHostname
