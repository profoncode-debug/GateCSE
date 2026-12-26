(() => {
  'use strict';
  const $ = (s, root=document) => root.querySelector(s);
  const $$ = (s, root=document) => [...root.querySelectorAll(s)];
  const data = JSON.parse($('#question-data').textContent);
  const sourcePages = JSON.parse($('#source-data').textContent);
  const coverage = JSON.parse($('#coverage-data').textContent);
  const declarations = JSON.parse($('#declaration-data').textContent);
  const byId = new Map(data.map(q => [q.id, q]));
  const storageKey = 'gate-c-programming-pdf-v1';
  let saved = {mastered:[], bookmarks:[], answers:{}};
  let storageAvailable = true;
  try {
    const raw = JSON.parse(localStorage.getItem(storageKey));
    if (raw && typeof raw === 'object') {
      saved.mastered = Array.isArray(raw.mastered) ? raw.mastered.filter(id=>byId.has(id)) : [];
      saved.bookmarks = Array.isArray(raw.bookmarks) ? raw.bookmarks.filter(id=>byId.has(id)) : [];
      saved.answers = raw.answers && typeof raw.answers==='object' && !Array.isArray(raw.answers) ? raw.answers : {};
    }
  } catch (_) { storageAvailable = false; }
  const persist = () => {
    try { localStorage.setItem(storageKey,JSON.stringify(saved)); }
    catch (_) { storageAvailable=false; }
    $('#save-note').textContent = storageAvailable ? 'Answers, bookmarks, and mastery save in this browser.' : 'Browser storage is unavailable; progress lasts for this visit.';
  };
  function syncProgress() {
    for (const q of data) {
      const el = $('#'+q.id);
      const mastered = saved.mastered.includes(q.id), bookmarked=saved.bookmarks.includes(q.id);
      el.classList.toggle('mastered',mastered);
      el.classList.toggle('bookmarked',bookmarked);
      const m=$('.mark-mastered',el), b=$('.bookmark',el);
      m.setAttribute('aria-pressed',String(mastered));
      m.textContent=mastered?'Mastered ✓':'Mark as mastered';
      b.setAttribute('aria-pressed',String(bookmarked));
      b.textContent=bookmarked?'Bookmarked ★':'Bookmark';
      const link=$('#qi-'+q.id);
      link.dataset.mastered=String(mastered);
      link.dataset.bookmarked=String(bookmarked);
    }
    $('#mastery-progress').value=saved.mastered.length;
    $('#mastery-count').textContent=saved.mastered.length+' / '+data.length+' mastered';
  }
  const normalize = value => String(value).trim().toLowerCase().replace(/−/g,'-').replace(/\\n/g,' ').replace(/[\s,;:()[\]{}"']/g,'');
  for (const q of data) {
    const card=$('#'+q.id), input=$('.answer-input',card), feedback=$('.answer-feedback',card);
    input.value=typeof saved.answers[q.id]==='string'?saved.answers[q.id]:'';
    input.addEventListener('input',()=> { saved.answers[q.id]=input.value; feedback.textContent=''; persist(); });
    $('.answer-form',card).addEventListener('submit',event=> {
      event.preventDefault();
      if (!input.value.trim()) { feedback.textContent='Enter your prediction first.'; feedback.dataset.state='incorrect'; input.focus(); return; }
      const accepted=[q.answer,...q.aliases].map(normalize);
      const correct=accepted.includes(normalize(input.value));
      feedback.dataset.state=correct?'correct':'incorrect';
      feedback.textContent=correct?'Correct. Open the solution to check the reasoning.':'Not matched. Check the requested order and the assumptions, or open the worked solution.';
    });
    $('.mark-mastered',card).addEventListener('click',()=> {
      saved.mastered=saved.mastered.includes(q.id)?saved.mastered.filter(x=>x!==q.id):[...saved.mastered,q.id];
      persist(); syncProgress(); applyFilters();
    });
    $('.bookmark',card).addEventListener('click',()=> {
      saved.bookmarks=saved.bookmarks.includes(q.id)?saved.bookmarks.filter(x=>x!==q.id):[...saved.bookmarks,q.id];
      persist(); syncProgress(); applyFilters();
    });
  }
  let mode='all';
  function setMode(next) {
    mode=next; document.body.dataset.mode=mode;
    $$('[data-set-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.setMode===mode)));
    applyFilters();
  }
  function applyFilters() {
    const query=$('#notes-search').value.trim().toLowerCase();
    const kind=$('#practice-filter').value;
    const page=$('#question-page').value;
    let shown=0, visibleTopics=0;
    const match=new Map();
    for (const q of data) {
      const el=$('#'+q.id);
      const textMatch=!query || el.textContent.toLowerCase().includes(query);
      const kindMatch=kind==='all'||kind==='bookmarks'&&saved.bookmarks.includes(q.id)||kind==='remaining'&&!saved.mastered.includes(q.id)||kind==='mastered'&&saved.mastered.includes(q.id)||kind==='gate'&&q.tag.toLowerCase().includes('gate')||kind==='corrections'&&Boolean(q.correction);
      const visible=textMatch&&kindMatch&&(!page||q.page===Number(page));
      match.set(q.id,visible); el.hidden=!visible;
      $('#qi-'+q.id).hidden=!visible;
      if (visible) shown++;
      if (query && visible) el.open=true;
    }
    for (const topic of $$('.topic')) {
      const own=data.filter(q=>q.section===topic.id);
      const visibleQuestions=own.some(q=>match.get(q.id));
      const text=($('h2',topic).textContent+' '+$$('.theory',topic).map(block=>block.textContent).join(' ')).toLowerCase();
      const theoryMatch=(!query||text.includes(query))&&kind==='all'&&!page;
      topic.hidden=mode==='questions'?!visibleQuestions:mode==='notes'?!theoryMatch:!(visibleQuestions||theoryMatch);
      if (!topic.hidden) visibleTopics++;
      const heading=$('.practice-title',topic); if(heading) heading.hidden=!visibleQuestions;
    }
    $('#search-status').textContent=query||kind!=='all'||page?`${visibleTopics} topic sections · ${shown} matching questions`:`${data.length} questions · choose a topic or try a question`;
    $('#question-count').textContent=`${shown} / ${data.length} questions`;
    $('#no-results').hidden=visibleTopics>0;
    $('#question-index-empty').hidden=shown>0;
  }
  $('#notes-search').addEventListener('input',applyFilters);
  $('#practice-filter').addEventListener('change',()=> { if($('#practice-filter').value!=='all') setMode('questions'); else applyFilters(); });
  $('#question-page').addEventListener('change',()=> { if($('#question-page').value) setMode('questions'); else applyFilters(); });
  $$('[data-set-mode]').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.setMode)));
  $('#clear-filters').addEventListener('click',()=> { $('#notes-search').value=''; $('#practice-filter').value='all'; $('#question-page').value=''; applyFilters(); });
  $('#expand-questions').addEventListener('click',()=> $$('.question:not([hidden])').forEach(d=>d.open=true));
  $('#collapse-questions').addEventListener('click',()=> $$('.question').forEach(d=>d.open=false));
  $('#reset-practice').addEventListener('click',()=> {
    if(!confirm('Clear your saved answers, bookmarks, and mastery for these C notes?')) return;
    saved={mastered:[],bookmarks:[],answers:{}};
    $$('.answer-input').forEach(el=>el.value=''); $$('.answer-feedback').forEach(el=>el.textContent='');
    persist(); syncProgress(); applyFilters();
  });
  function revealHash() {
    let id;
    try { id=decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    const target=document.getElementById(id);
    if(!target) return;
    if(target.tagName==='DETAILS') target.open=true;
    if (target.classList.contains('question')||target.classList.contains('topic')) {
      $('#notes-search').value=''; $('#practice-filter').value='all'; $('#question-page').value='';
      if(target.classList.contains('question')) { setMode('all'); target.open=true; }
      else { if(mode==='questions') setMode('all'); else applyFilters(); }
      requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
    }
  }
  window.addEventListener('hashchange',revealHash);
  document.addEventListener('click',e=> {
    const a=e.target.closest('a[href^="#"]');
    if(a&&a.hash===location.hash) requestAnimationFrame(revealHash);
  });
  if ('IntersectionObserver' in window) {
    const observer=new IntersectionObserver(entries=> {
      const visible=entries.filter(e=>e.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top);
      if(!visible.length) return;
      $$('.sidebar nav a').forEach(a=> { const active=a.hash==='#'+visible[0].target.id; a.classList.toggle('active',active); if(active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current'); });
    },{rootMargin:'-80px 0px -65% 0px',threshold:0});
    $$('.topic').forEach(t=>observer.observe(t));
  }

  // Fixed teaching models: these visualizers do not execute arbitrary C.
  const toBits=(n,width)=>BigInt.asUintN(width,n).toString(2).padStart(width,'0').match(/.{1,4}/g).join(' ');
  const typeInfo=s=>({signed:s[0]==='s',width:Number(s.slice(1))});
  function integerLab() {
    const raw=$('#int-value').value, result=$('#int-result');
    if(!/^-?\d+$/.test(raw)||!$('#int-value').validity.valid) {result.textContent='Enter an integer within the input range.';return;}
    const value=BigInt(raw), src=typeInfo($('#int-source').value), dst=typeInfo($('#int-dest').value);
    const source=src.signed?BigInt.asIntN(src.width,value):BigInt.asUintN(src.width,value);
    const dest=dst.signed?BigInt.asIntN(dst.width,source):BigInt.asUintN(dst.width,source);
    const action=dst.width>src.width?(src.signed&&source<0n?'sign extension':'zero extension'):dst.width<src.width?'narrowing':'same-width conversion';
    result.replaceChildren();
    const line=document.createElement('div');line.textContent=`Stored source: ${source} → destination: ${dest} · ${action}`;result.append(line);
    for(const [label,n,width] of [['Source',source,src.width],['Destination',dest,dst.width]]) { const div=document.createElement('div');div.className='bits';div.textContent=label+': '+toBits(n,width);result.append(div); }
  }
  ['int-value','int-source','int-dest'].forEach(id=>$('#'+id).addEventListener('input',integerLab)); integerLab();

  const switchSteps=[['Start', 'i has not entered the loop yet.',0],['i=0, i+k=−1','No matching case → default: 1 printf.',1],['i=1, i+k=0','No matching case → default: 1 printf.',2],['i=2, i+k=1','case 1 → case 2 → case 3 → default: 3 printfs.',5],['i=3, i+k=2','case 2 → case 3 → default: 3 printfs.',8],['i=4, i+k=3','case 3 → default: 2 printfs. Loop ends.',10]];
  let switchStep=0;
  function renderSwitch() {const [title,body,count]=switchSteps[switchStep];$('#switch-result').innerHTML=`<div class="trace-step"><strong>${title}</strong><br>${body}<br>Total printf executions: <strong>${count}</strong></div>`;$('#switch-next').disabled=switchStep===switchSteps.length-1;}
  $('#switch-next').addEventListener('click',()=>{switchStep++;renderSwitch();});$('#switch-reset').addEventListener('click',()=>{switchStep=0;renderSwitch();});renderSwitch();
  const logicSteps=[[[0,1,2],'Not evaluated','Start at the left operand.'],[[1,1,2],'Pending','i++ yields 0 (false), then i becomes 1. Evaluate the next operand.'],[[1,2,2],1,'j++ yields 1 (true), then j becomes 2. OR stops; k++ is skipped. m=1.']];
  let logicStep=0;
  function renderLogic(){const [values,m,message]=logicSteps[logicStep];$('#logic-result').innerHTML=`<div class="trace-values">${values.map((v,i)=>`<span>${['i','j','k'][i]}=${v}</span>`).join('')}<span>m=${m}</span></div><div class="trace-step">${message}</div>`;$('#logic-next').disabled=logicStep===2;}
  $('#logic-next').addEventListener('click',()=>{logicStep++;renderLogic();});$('#logic-reset').addEventListener('click',()=>{logicStep=0;renderLogic();});renderLogic();
  let recursionStep=0;
  function renderRecursion() {
    const depth=recursionStep<=5?recursionStep+1:Math.max(0,11-recursionStep);
    const n=Math.max(0,5-recursionStep), prints=Math.max(0,recursionStep-6);
    let text=recursionStep===0?'Enter the initial func call with shared n=5.':recursionStep<=5?`Decrement shared n to ${n}; call func again. ${depth} active calls.`:recursionStep===6?'Base case n==0 returns without printing.':`Return through an earlier call; print shared n=0. ${prints} of 5 zeros printed.`;
    $('#rec-result').innerHTML=`<div class="trace-values"><span>shared n=${n}</span><span>active calls=${depth}</span><span>output=${prints?'0'.repeat(prints):'(empty)'}</span></div><div class="trace-step">${text}</div>`;
    $('#rec-next').disabled=recursionStep===11;
  }
  $('#rec-next').addEventListener('click',()=>{recursionStep++;renderRecursion();});$('#rec-reset').addEventListener('click',()=>{recursionStep=0;renderRecursion();});renderRecursion();

  function strideLab() {
    const offset=Number($('#stride-offset').value), size=Number($('#stride-type').value);
    if(!$('#stride-offset').value||!$('#stride-offset').validity.valid){$('#stride-result').textContent='Choose an integer offset from 0 to 6.';return;}
    $('#stride-cells').innerHTML=Array.from({length:7},(_,i)=>`<div class="cell ${i===offset?'selected':''} ${i===6?'past':''}"><small>${i===6?'one-past':'element '+i}</small><strong>${1000+i*size}</strong><small>byte address</small></div>`).join('');
    $('#stride-result').textContent=`p+${offset}: 1000 + ${offset}×${size} = ${1000+offset*size}. ${offset===6?'One-past: valid to form, invalid to dereference.':'This points to element '+offset+'.'}`;
  }
  ['stride-offset','stride-type'].forEach(id=>$('#'+id).addEventListener('input',strideLab));strideLab();
  function endianLab() {
    const input=$('#endian-value');if(!input.value||!input.validity.valid){$('#endian-result').textContent='Enter an unsigned 32-bit integer.';return;}
    const n=Number(input.value);let bytes=[0,1,2,3].map(i=>Math.floor(n/2**(8*i))%256);
    const little=$('#endian-order').value==='little';if(!little)bytes.reverse();
    const signed=$('#endian-signed').checked;
    $('#endian-cells').innerHTML=bytes.map((b,i)=>`<div class="cell"><small>address ${1000+i}</small><strong>${b.toString(16).padStart(2,'0').toUpperCase()}</strong><small>decimal ${signed&&b>127?b-256:b}</small></div>`).join('');
    $('#endian-result').textContent=`0x${n.toString(16).padStart(8,'0').toUpperCase()} · ${little?'least':'most'} significant byte first. Byte values: ${bytes.map(b=>signed&&b>127?b-256:b).join(', ')}.`;
  }
  ['endian-value','endian-order','endian-signed'].forEach(id=>$('#'+id).addEventListener('input',endianLab));endianLab();
  const grid=[[1,2,3,10],[4,5,6,11],[7,8,9,12],[16,15,14,13]];
  function renderMatrix() {
    const r=Number($('#matrix-row').value),c=Number($('#matrix-col').value);
    if(!$('#matrix-row').value||!$('#matrix-col').value||!$('#matrix-row').validity.valid||!$('#matrix-col').validity.valid) {$('#matrix-result').textContent='Choose integer row and column indices from 0 to 3.';return;}
    $('#matrix-grid').innerHTML=grid.flatMap((row,i)=>row.map((v,j)=>`<button type="button" data-row="${i}" data-col="${j}" aria-label="Row ${i}, column ${j}, value ${v}" aria-pressed="${i===r&&j===c}"><strong>${v}</strong><small>[${i}][${j}]</small></button>`)).join('');
    $('#matrix-result').textContent=`a[${r}][${c}] = *(*(a+${r})+${c}) = ${grid[r][c]}. Offset: (${r}×4 + ${c})×4 = ${(r*4+c)*4} bytes. Model address: ${1000+(r*4+c)*4}.`;
  }
  ['matrix-row','matrix-col'].forEach(id=>$('#'+id).addEventListener('input',renderMatrix));
  $('#matrix-grid').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;$('#matrix-row').value=b.dataset.row;$('#matrix-col').value=b.dataset.col;renderMatrix();});renderMatrix();
  for(const [src] of declarations){const option=document.createElement('option');option.textContent=src;$('#declaration-choice').append(option);}
  const showDeclaration=()=>$('#declaration-result').textContent=declarations[$('#declaration-choice').selectedIndex][1];
  $('#declaration-choice').addEventListener('change',showDeclaration);showDeclaration();
  $('#matrix-reveal').addEventListener('click',()=>$$('.matrix-answer').forEach(d=>d.open=true));
  $('#matrix-hide').addEventListener('click',()=>$$('.matrix-answer').forEach(d=>d.open=false));

  function showSource(page) {
    const record=sourcePages[page-1];
    $('#source-page-title').textContent=`PDF page ${page} of 53`;
    $('#source-excerpt').textContent=record.text;
    $('#source-open').href=`assets/c-programming-source.pdf#page=${page}`;
    $('#source-open').textContent=`Open original PDF at page ${page} ↗`;
    const links=coverage[String(page)];
    $('#source-topic-links').replaceChildren();
    for(const [id,title] of links){const a=document.createElement('a');a.href='#'+id;a.textContent=title;$('#source-topic-links').append(a,document.createTextNode(' · '));}
    const ids=data.filter(q=>q.page===page);
    $('#source-question-links').replaceChildren();
    if(!ids.length)$('#source-question-links').textContent='Concepts, illustrations, continuation, or solution page; see the topic links above.';
    else for(const q of ids){const a=document.createElement('a');a.href='#'+q.id;a.textContent=q.number;$('#source-question-links').append(a,document.createTextNode(' '));}
    $$('.page-map button').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.page)===page)));
  }
  $('.page-map').addEventListener('click',event=>{const b=event.target.closest('[data-page]');if(b)showSource(Number(b.dataset.page));});showSource(1);
  let printState=null;
  window.addEventListener('beforeprint',()=> { printState=$$('details').map(d=>[d,d.open]);$$('details').forEach(d=>d.open=true); });
  window.addEventListener('afterprint',()=> {if(printState)for(const [d,open]of printState)d.open=open;printState=null;});
  $('#print-notes').addEventListener('click',()=>window.print());
  syncProgress();persist();applyFilters();revealHash();
})();
