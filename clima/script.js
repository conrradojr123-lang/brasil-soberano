const LAT=-5.7945,LON=-35.2110;
async function fetchWeather(){
try{
const r=await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,weather_code&timezone=America%2FFortaleza`);
const d=await r.json();const c=d.current;
document.getElementById('temp').textContent=Math.round(c.temperature_2m)+'°C';
document.getElementById('feel').textContent=Math.round(c.apparent_temperature)+'°C';
document.getElementById('hum').textContent=c.relative_humidity_2m+'%';
document.getElementById('wind').textContent=Math.round(c.wind_speed_10m)+' km/h';
document.getElementById('rain').textContent=c.precipitation>0?c.precipitation+' mm':'Sem chuva';
document.getElementById('updated').textContent=new Date().toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'});
}catch(e){document.getElementById('rain').textContent='Erro na API';}
}
fetchWeather();setInterval(fetchWeather,300000);