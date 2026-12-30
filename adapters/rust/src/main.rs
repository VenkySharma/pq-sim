// Illustrative JSON-in/JSON-out adapter; no cryptographic operation is executed.
use std::io::{self, Read};
fn field<'a>(s:&'a str,k:&str)->&'a str { s.split(&format!("\"{}\"",k)).nth(1).and_then(|x|x.split(':').nth(1)).and_then(|x|x.split('"').nth(1)).unwrap_or("") }
fn number(s:&str,k:&str)->f64 { s.split(&format!("\"{}\"",k)).nth(1).and_then(|x|x.split(':').nth(1)).and_then(|x|x.split(|c:char| !c.is_ascii_digit() && c!='.').next()).and_then(|x|x.parse().ok()).unwrap_or(20.0) }
fn main(){
 let mut input=String::new();io::stdin().read_to_string(&mut input).unwrap();
 let kem=field(&input,"kem");let sig=field(&input,"signature");let rtt=number(&input,"network_rtt_ms");
 let (k,pk,ct)=if kem=="ML-KEM-512"{(.095,800,768)}else if kem=="ML-KEM-1024"{(.15,1568,1568)}else if kem=="X25519"{(.04,32,32)}else{(.12,1184,1088)};
 let (s,spk,ss)=if sig=="ML-DSA-44"{(.42,1312,2420)}else if sig=="ML-DSA-87"{(.95,2592,4627)}else if sig=="Falcon-512"{(.22,897,666)}else if sig.starts_with("SLH"){(5.4,32,7856)}else{(.68,1952,3309)};
 let crypto=.10+.105+(.12+k)+(k+.08)+.18+s+.25+.09;let total=crypto+rtt;
 println!("{{\"mode\":\"simulation_estimate\",\"backend\":\"rust\",\"kem\":\"{}\",\"signature\":\"{}\",\"iterations\":1,\"stages\":[{{\"name\":\"TLS 1.3 cryptographic work (aggregate)\",\"actor\":\"Both\",\"estimated_ms\":{}}}],\"metrics\":{{\"estimated_crypto_ms\":{},\"network_rtt_contribution_ms\":{},\"estimated_handshake_ms\":{},\"estimated_median_ms\":{},\"estimated_p95_ms\":{},\"model_evaluation_ms\":0,\"public_key_bytes\":{},\"kem_ciphertext_bytes\":{},\"signature_bytes\":{},\"estimated_certificate_flight_bytes\":{},\"estimated_crypto_payload_bytes\":{}}},\"disclaimer\":\"Illustrative adapter model only; not measured cryptography or TLS wire results.\"}}",kem,sig,crypto,crypto,rtt,total,total,total,pk+spk,ct,ss,spk+ss+900,pk+ct+spk+ss);
}
