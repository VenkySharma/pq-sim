/* Illustrative adapter only: no cryptographic operations are performed. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
int main(void) {
    char in[4096]={0}; if(!fgets(in,sizeof(in),stdin)) return 1;
    char *kem=strstr(in,"\"kem\""), *sig=strstr(in,"\"signature\"");
    char *backend="c"; double k=0.12,s=0.68; int pk=1184,ct=1088,spk=1952,ss=3309;
    if(kem && strstr(kem,"ML-KEM-512")){k=.095;pk=800;ct=768;}
    if(kem && strstr(kem,"ML-KEM-1024")){k=.15;pk=1568;ct=1568;}
    if(kem && strstr(kem,"X25519")){k=.04;pk=32;ct=32;}
    if(sig && strstr(sig,"ML-DSA-44")){s=.42;spk=1312;ss=2420;}
    if(sig && strstr(sig,"ML-DSA-87")){s=.95;spk=2592;ss=4627;}
    if(sig && strstr(sig,"Falcon-512")){s=.22;spk=897;ss=666;}
    if(sig && strstr(sig,"SLH-DSA")){s=5.4;spk=32;ss=7856;}
    double rtt=20; char *r=strstr(in,"\"network_rtt_ms\""); if(r) rtt=atof(strchr(r,':')+1);
    double crypto=.10+.105*.92+(.12+k)*.92+(k+.08)*.92+.18*.92+s*.92+.25*.92+.09*.92;
    double total=crypto+rtt;
    printf("{\"mode\":\"simulation_estimate\",\"backend\":\"%s\",\"kem\":\"model\",\"signature\":\"model\",\"iterations\":1,",backend);
    printf("\"stages\":[{\"name\":\"TLS 1.3 cryptographic work (aggregate)\",\"actor\":\"Both\",\"estimated_ms\":%.4f}],",crypto);
    printf("\"metrics\":{\"estimated_crypto_ms\":%.4f,\"network_rtt_contribution_ms\":%.4f,\"estimated_handshake_ms\":%.4f,\"estimated_median_ms\":%.4f,\"estimated_p95_ms\":%.4f,\"model_evaluation_ms\":0,\"public_key_bytes\":%d,\"kem_ciphertext_bytes\":%d,\"signature_bytes\":%d,\"estimated_certificate_flight_bytes\":%d,\"estimated_crypto_payload_bytes\":%d},",crypto,rtt,total,total,total,pk+spk,ct,ss,spk+ss+900,pk+ct+spk+ss);
    printf("\"disclaimer\":\"Illustrative adapter model only; not measured cryptography or TLS wire results.\"}\n");
    return 0;
}
