const LAT=-5.7945,LON=-35.2110;
function descricaoEditorial(code){
const t={
0:'Céu limpo, sem uma nuvem no horizonte.',
1:'Principalmente limpo, com algumas nuvens dispersas.',
2:'Parcialmente nublado, o sol disputa espaço com as nuvens.',
3:'Nublado, o céu inteiro coberto de cinza.',
45:'Nevoeiro denso, a cidade some a cem metros.',
48:'Geada de nevoeiro, o ar úmido cristaliza.',
51:'Garoa fraca, quase não molha.',
53:'Garoa moderada, o asfalto escurece.',
55:'Garoa intensa, parece chuva sem compromisso.',
61:'Chuva fraca, gotas espaçadas.',
63:'Chuva moderada, ritmo constante.',
65:'Chuva forte, o som na laje não para.',
80:'Aguaceiro passageiro, cai e some.',
81:'Aguaceiro forte, alaga a calçada em minutos.',
82:'Aguaceiro violento, trovão incluso.',
95:'Trovoada com raios, o céu rasga.',
96:'Trovoada com granizo, o telhado avisa.',
99:'Trovoada severa, fique em casa.'
};return t[code]||'Condição não catalogada.';
}
let alertaAtivo=false;
function alertaSonoro(code){
if(code>65&&!alertaAtivo){
alertaAtivo=true;
try{const ctx=new(window.AudioContext||window.webkitAudioContext)();const o=ctx.createOscillator();const g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.type='sawtooth';o.frequency.value=180;g.gain.setValueAtTime(0.3,ctx.currentTime);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+1.2);o.start();o.stop(ctx.currentTime+1.2);}catch(e){}}
else if(code<=65){alertaAtivo=false;}
}
async function fetchWeather(){
try{
const r=await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,weather_code&timezone=America%2FFortaleza`);
const d=await r.json();const c=d.current;
document.getElementById('temp').textContent=Math.round(c.temperature_2m)+'°C';
document.getElementById('feel').textContent=Math.round(c.apparent_temperature)+'°C';
document.getElementById('hum').textContent=c.relative_humidity_2m+'%';
document.getElementById('wind').textContent=Math.round(c.wind_speed_10m)+' km/h';
document.getElementById('rain').textContent=c.precipitation>0?c.precipitation+' mm':'Sem chuva';
document.getElementById('desc').textContent=descricaoEditorial(c.weather_code);
document.getElementById('updated').textContent=new Date().toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'});
alertaSonoro(c.weather_code);
}catch(e){document.getElementById('rain').textContent='Erro na API';}
}
fetchWeather();setInterval(fetchWeather,300000);