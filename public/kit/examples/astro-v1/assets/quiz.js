const score=document.querySelector('#score'),room=document.querySelector('#room'),note=document.querySelector('#note');
let total=Number(localStorage.getItem('astro.hits')||0), picked=false, ws;
function progress(){score.textContent='本机累计答对 '+total+' 次'}
progress();
const votes=new Map();
function show(){room.textContent='本轮提交 '+votes.size+' 份 · 正确 '+[...votes.values()].filter(x=>x===0).length+' 份'}
if(/^https?:$/.test(location.protocol)){
 ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/_lanlet/ws?channel=astro');
 ws.onmessage=({data})=>{
  const e=JSON.parse(data);
  if(e.type==='welcome')show();
  if(e.type==='message'&&[0,1,2].includes(e.data?.pick)){votes.set(e.from,e.data.pick);show()}
 };
 ws.onclose=()=>room.textContent='本机练习';
}
document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
 if(picked)return;
 picked=true;b.classList.add('on');
 if(i===0){total++;localStorage.setItem('astro.hits',total);progress()}
 note.textContent=(i===0?'答对了！':'再想想。')+'离太阳最近的是水星。';
 if(ws?.readyState===1){votes.set('me',i);show();ws.send(JSON.stringify({type:'send',data:{pick:i}}))}
});
