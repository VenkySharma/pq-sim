const $ = id => document.getElementById(id);
$("rtt").addEventListener("input", () => $("rttValue").textContent = `${$("rtt").value} ms`);
$("iterations").addEventListener("input", () => $("iterationsValue").textContent = $("iterations").value);

function bytes(n){return `${Number(n).toLocaleString()} B`}
function ms(n){return `${Number(n).toFixed(3)} ms`}

$("run").addEventListener("click", async () => {
  const button = $("run"), err = $("error");
  button.disabled = true; button.textContent = "Running simulation…"; err.textContent = "";
  const body = {
    backend: $("backend").value, kem: $("kem").value, signature: $("signature").value,
    iterations: Number($("iterations").value), network_rtt_ms: Number($("rtt").value),
    include_application_data: $("appdata").checked
  };
  try {
    const response = await fetch("/api/simulate", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
    const data = await response.json();
    if(!response.ok) throw new Error(data.detail || "Simulation failed");
    render(data);
  } catch(e){err.textContent = e.message;}
  finally {button.disabled = false; button.textContent = "▶ Run handshake simulation";}
});

function render(d){
  const m=d.metrics;
  $("handshake").textContent=ms(m.estimated_handshake_ms);
  $("crypto").textContent=ms(m.estimated_crypto_ms);
  $("p95").textContent=ms(m.estimated_p95_ms);
  $("payload").textContent=bytes(m.estimated_crypto_payload_bytes);
  const max=Math.max(...d.stages.map(x=>x.estimated_ms),0.001);
  $("bars").innerHTML=d.stages.map(s=>`<div class="barrow"><span class="barlabel">${s.name}</span><div class="track"><div class="fill" style="width:${Math.max(1,s.estimated_ms/max*100)}%"></div></div><span class="barvalue">${ms(s.estimated_ms)}</span></div>`).join("");
  $("sizes").innerHTML=[
    ["KEM public key",m.public_key_bytes],["KEM ciphertext",m.kem_ciphertext_bytes],
    ["Signature",m.signature_bytes],["Certificate flight (estimate)",m.estimated_certificate_flight_bytes]
  ].map(([k,v])=>`<div class="sizebox"><small>${k}</small><strong>${bytes(v)}</strong></div>`).join("");
  document.querySelectorAll(".stage").forEach(x=>x.classList.remove("active"));
  document.querySelectorAll(".stage").forEach((x,i)=>{if(i<d.stages.length)x.classList.add("active")});
}
