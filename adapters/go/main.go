// Illustrative JSON adapter. It models timings; it does not execute cryptography.
package main
import("encoding/json";"fmt";"os";"bufio";"strings")
type Input struct{KEM string `json:"kem"`; Signature string `json:"signature"`; Network float64 `json:"network_rtt_ms"`}
func main(){var x Input; _=json.NewDecoder(bufio.NewReader(os.Stdin)).Decode(&x)
 k,pk,ct:=0.12,1184,1088; if strings.Contains(x.KEM,"512"){k=.095;pk=800;ct=768};if strings.Contains(x.KEM,"1024"){k=.15;pk=1568;ct=1568};if x.KEM=="X25519"{k=.04;pk=32;ct=32}
 s,spk,ss:=.68,1952,3309;if strings.Contains(x.Signature,"44"){s=.42;spk=1312;ss=2420};if strings.Contains(x.Signature,"87"){s=.95;spk=2592;ss=4627};if strings.Contains(x.Signature,"Falcon"){s=.22;spk=897;ss=666};if strings.Contains(x.Signature,"SLH"){s=5.4;spk=32;ss=7856}
 crypto:=.10+.105+(.12+k)+(k+.08)+.18+s+.25+.09; total:=crypto+x.Network
 out:=map[string]any{"mode":"simulation_estimate","backend":"go","kem":x.KEM,"signature":x.Signature,"iterations":1,"stages":[]any{map[string]any{"name":"TLS 1.3 cryptographic work (aggregate)","actor":"Both","estimated_ms":crypto}},"metrics":map[string]any{"estimated_crypto_ms":crypto,"network_rtt_contribution_ms":x.Network,"estimated_handshake_ms":total,"estimated_median_ms":total,"estimated_p95_ms":total,"model_evaluation_ms":0,"public_key_bytes":pk+spk,"kem_ciphertext_bytes":ct,"signature_bytes":ss,"estimated_certificate_flight_bytes":spk+ss+900,"estimated_crypto_payload_bytes":pk+ct+spk+ss},"disclaimer":"Illustrative adapter model only; not measured cryptography or TLS wire results."}
 _=json.NewEncoder(os.Stdout).Encode(out);fmt.Fprint(os.Stderr,"")
}
