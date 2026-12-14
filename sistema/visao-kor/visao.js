// Visão do S.O.K.: quem comanda câmeras e visual é o K-O.R; aqui só chama
// Uso neste foco: receber visão do K-O.R para o sistema todo
async function abrirCamera(video){
  const stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:'user'},audio:false});
  video.srcObject = stream; return stream;
}
