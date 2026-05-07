const $ = (s) => document.querySelector(s);
const api = (p, opts={}) => fetch(p, {headers:{'Content-Type':'application/json'}, ...opts}).then(r=>r.json());
const asBody = (form) => JSON.stringify(Object.fromEntries(new FormData(form).entries()));

async function loadSummary(){
  const s = await api('/api/summary');
  $('#summary').innerHTML = [
    ['Postęp odpowiedzi', `${s.completion_percent}%`, `${s.questions_answered}/${s.questions_total} pytań`],
    ['Koszt', `$${Number(s.total_cost).toFixed(2)}`, `${s.input_tokens} input / ${s.output_tokens} output tokens`],
    ['Quality checks', s.quality_by_status.reduce((a,x)=>a+x.count,0), s.quality_by_status.map(x=>`${x.status}: ${x.count}`).join(', ')]
  ].map(c=>`<article class="card"><small>${c[0]}</small><strong>${c[1]}</strong><span>${c[2]}</span></article>`).join('');
}
async function loadAgenda(){
  const sections = await api('/api/sections');
  $('#sections').innerHTML = sections.map(sec=>`<article class="section"><h2>${sec.position}. ${sec.title}</h2>${sec.questions.map(q=>`<div class="question"><b>${q.text}</b> <span class="status">${q.status}</span><textarea data-id="${q.id}" placeholder="Odpowiedź zespołu...">${q.answer}</textarea><button onclick="saveAnswer(${q.id})">Zapisz odpowiedź</button></div>`).join('')}</article>`).join('');
}
async function saveAnswer(id){
  const answer = document.querySelector(`textarea[data-id="${id}"]`).value;
  await api(`/api/answers/${id}`, {method:'PUT', body:JSON.stringify({answer, status: answer.trim()?'answered':'todo'})});
  await loadAgenda(); await loadSummary();
}
window.saveAnswer = saveAnswer;

async function loadList(kind, target, render){
  const data = await api(`/api/${kind}`);
  $(target).innerHTML = data.map(render).join('') || '<p>Brak wpisów.</p>';
}
function card(fields){ return `<article class="card">${fields.filter(Boolean).map(f=>`<p>${f}</p>`).join('')}</article>`; }
async function refreshAll(){
  await loadSummary(); await loadAgenda();
  await loadList('artifacts','#artifactList',x=>card([`<b>${x.title}</b>`,x.type,`Owner: ${x.owner}`,x.url?`<a href="${x.url}">${x.url}</a>`:'',x.notes]));
  await loadList('costs','#costList',x=>card([`<b>${x.label}</b>`,x.provider,`${x.input_tokens}/${x.output_tokens} tokens`,`Koszt: ${x.amount} ${x.currency}`]));
  await loadList('quality','#qualityList',x=>card([`<b>${x.name}</b>`,`${x.category} · ${x.status}`,x.evidence]));
  await loadList('insights','#insightList',x=>card([`<b>${x.kind}</b>`,x.text,`Impact: ${x.impact}`]));
  await loadList('demo-script','#demoList',x=>`<li><b>${x.position}. ${x.title}</b> — ${x.speaker}<p>${x.script}</p><small>${x.duration_seconds}s</small></li>`);
}
function bindForm(id, endpoint){
  $(id).addEventListener('submit', async e => { e.preventDefault(); await api(`/api/${endpoint}`, {method:'POST', body:asBody(e.target)}); e.target.reset(); await refreshAll(); });
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav button,.tab').forEach(x=>x.classList.remove('active'));b.classList.add('active');$('#'+b.dataset.tab).classList.add('active')});
bindForm('#artifactForm','artifacts'); bindForm('#costForm','costs'); bindForm('#qualityForm','quality'); bindForm('#insightForm','insights'); bindForm('#demoForm','demo-script');
refreshAll();
