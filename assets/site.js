(function(){
  // lightbox
  var lb=document.createElement('div');lb.className='lb';lb.innerHTML='<img alt="">';document.body.appendChild(lb);
  var lbi=lb.querySelector('img');
  document.querySelectorAll('figure img').forEach(function(img){
    img.addEventListener('click',function(){lbi.src=img.src;lbi.alt=img.alt;lb.classList.add('on');});
  });
  lb.addEventListener('click',function(){lb.classList.remove('on');});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.classList.remove('on');});

  // copy buttons
  document.querySelectorAll('pre.prompt').forEach(function(pre){
    var b=document.createElement('button');b.className='cp';b.type='button';b.textContent='복사';
    b.addEventListener('click',function(){
      var t=pre.getAttribute('data-text')||pre.innerText.replace(/복사(됨)?$/,'').trim();
      var done=function(){b.textContent='복사됨';b.classList.add('ok');setTimeout(function(){b.textContent='복사';b.classList.remove('ok');},1400);};
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,function(){fallback(t);done();});}else{fallback(t);done();}
    });
    var box=document.createElement('div');box.className='prompt-box';pre.parentNode.insertBefore(box,pre);box.appendChild(pre);box.appendChild(b);
    if(pre.scrollHeight>pre.clientHeight+2){box.classList.add('long');var h=document.createElement('p');h.className='prompt-hint';h.textContent='길어서 스크롤됩니다. 복사 버튼은 전체를 복사합니다.';box.appendChild(h);}
  });
  function fallback(t){var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');}catch(e){}ta.remove();}

  // toc active
  var toc=[].slice.call(document.querySelectorAll('.toc a'));
  if(toc.length&&'IntersectionObserver' in window){
    var map={};toc.forEach(function(a){map[a.getAttribute('href').slice(1)]=a;});
    var io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){toc.forEach(function(a){a.classList.remove('on');});var a=map[e.target.id];if(a){a.classList.add('on');a.scrollIntoView({block:'nearest',inline:'center',behavior:'smooth'});}}
    });},{rootMargin:'-35% 0px -60% 0px'});
    Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el);});
  }

  // checklist persistence
  document.querySelectorAll('[data-checklist]').forEach(function(box){
    var key='reels-check-'+box.getAttribute('data-checklist');
    var inputs=[].slice.call(box.querySelectorAll('input[type=checkbox]'));
    var saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}');}catch(e){}
    var bar=document.querySelector('[data-progress="'+box.getAttribute('data-checklist')+'"]');
    function upd(){var n=inputs.filter(function(i){return i.checked;}).length;
      if(bar){bar.querySelector('i').style.width=(n/inputs.length*100)+'%';bar.parentNode.querySelector('.cnt').textContent=n+' / '+inputs.length;}
      var s={};inputs.forEach(function(i,k){if(i.checked)s[k]=1;});try{localStorage.setItem(key,JSON.stringify(s));}catch(e){}}
    inputs.forEach(function(i,k){if(saved[k])i.checked=true;i.addEventListener('change',upd);});
    var rs=document.querySelector('[data-reset="'+box.getAttribute('data-checklist')+'"]');
    if(rs)rs.addEventListener('click',function(){inputs.forEach(function(i){i.checked=false;});upd();});
    upd();
  });


  // worksheets: 칸에 적은 내용은 이 브라우저에만 저장
  var WSKEY='reels-ws';var ws={};try{ws=JSON.parse(localStorage.getItem(WSKEY)||'{}');}catch(e){}
  function wsSave(){try{localStorage.setItem(WSKEY,JSON.stringify(ws));}catch(e){}}
  document.querySelectorAll('[data-ws]').forEach(function(el){
    var k=el.getAttribute('data-ws');
    if(el.type==='checkbox'||el.type==='radio'){el.checked=!!ws[k];el.addEventListener('change',function(){
      if(el.type==='radio'){document.querySelectorAll('input[name="'+el.name+'"]').forEach(function(r){ws[r.getAttribute('data-ws')]=r.checked?1:0;});}else{ws[k]=el.checked?1:0;}wsSave();});}
    else{if(ws[k]!=null)el.value=ws[k];el.addEventListener('input',function(){ws[k]=el.value;wsSave();el.dispatchEvent(new Event('ws'));});}
  });
  document.querySelectorAll('[data-ws-clear]').forEach(function(b){b.addEventListener('click',function(){
    var box=b.closest(b.getAttribute('data-ws-clear'));if(!box)return;
    box.querySelectorAll('[data-ws]').forEach(function(el){var k=el.getAttribute('data-ws');delete ws[k];if(el.type==='checkbox'||el.type==='radio')el.checked=false;else el.value='';el.dispatchEvent(new Event('input'));});wsSave();});});

  function copyText(t,b,label){var done=function(){b.textContent='복사됨';setTimeout(function(){b.textContent=label;},1400);};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,function(){fallback(t);done();});}else{fallback(t);done();}}

  // 대본 기획 폼: 칸을 채우면 AI에게 보낼 메시지를 만듦
  document.querySelectorAll('[data-builder]').forEach(function(box){
    var out=box.querySelector('.bout');var base=document.getElementById(box.getAttribute('data-builder'));
    function f(n){var el=box.querySelector('[data-f="'+n+'"]');return el?el.value.trim():'';}
    function build(){var L=[];
      if(f('ref'))L.push('[레퍼런스 영상]\n'+f('ref'));
      var m=[];if(f('views'))m.push('조회수 '+f('views'));if(f('saves'))m.push('저장 '+f('saves'));if(f('shares'))m.push('공유 '+f('shares'));
      if(m.length)L.push('[성과] '+m.join(' / '));
      var b=[['biz','업종'],['prod','제품'],['tgt','타깃'],['diff','차별점'],['cta','CTA']].map(function(x,i){return f(x[0])?(i+1)+'. '+x[1]+': '+f(x[0]):'';}).filter(Boolean);
      if(b.length)L.push('[내 정보]\n'+b.join('\n'));
      out.textContent=L.join('\n\n')||'칸을 채우면 여기에 메시지가 만들어집니다.';out.classList.toggle('empty',!L.length);return L.join('\n\n');}
    box.querySelectorAll('[data-f]').forEach(function(el){el.addEventListener('input',build);});
    var c1=box.querySelector('[data-copy=msg]'),c2=box.querySelector('[data-copy=all]');
    if(c1)c1.addEventListener('click',function(){copyText(build(),c1,c1.textContent);});
    if(c2)c2.addEventListener('click',function(){copyText((base?base.getAttribute('data-text'):'')+'\n\n---\n\n'+build(),c2,c2.textContent);});
    build();
  });

  // V-Score 계산기
  document.querySelectorAll('[data-vscore]').forEach(function(box){
    var rs=[].slice.call(box.querySelectorAll('input[type=range]'));var out=box.querySelector('.vout');
    var bands=[[0.5,'구조적 실패'],[1.5,'생존선'],[2.5,'운영에 기대는 상태'],[3.5,'시스템화 단계'],[5,'구조적 우위'],[1e9,'자산형']];
    function calc(){var num=0,den=0;rs.forEach(function(r){var v=+r.value,w=+r.getAttribute('data-w');r.parentNode.querySelector('output').textContent=v;if(r.getAttribute('data-side')==='num')num+=v*w;else den+=v*w;});
      var V=den?num/den:0;var b=bands.filter(function(x){return V<x[0];})[0][1];out.innerHTML='<b>V = '+V.toFixed(2)+'</b><span>'+b+'</span>';}
    rs.forEach(function(r){r.addEventListener('input',calc);});calc();
  });

  // search (home)
  var q=document.getElementById('q'),res=document.getElementById('results');
  if(q&&res&&window.SEARCH_INDEX){
    var sel=-1;
    function norm(s){return (s||'').toLowerCase().replace(/\s+/g,'');}
    function run(){
      var v=q.value.trim();sel=-1;
      if(!v){res.classList.remove('on');res.innerHTML='';return;}
      var terms=v.toLowerCase().split(/\s+/).filter(Boolean);
      var hits=window.SEARCH_INDEX.map(function(it){
        var hay=norm(it.t+' '+it.k),score=0;
        for(var i=0;i<terms.length;i++){var t=norm(terms[i]);var p=hay.indexOf(t);if(p<0)return null;score+=(norm(it.t).indexOf(t)>=0?3:1);}
        return {it:it,s:score};
      }).filter(Boolean).sort(function(a,b){return b.s-a.s;}).slice(0,12);
      if(!hits.length){res.innerHTML='<div class="none">찾는 내용이 없어요. 다른 단어로 검색해 보세요. (예: 썸네일, 프로필, 해시태그)</div>';}
      else{res.innerHTML=hits.map(function(h){var it=h.it;return '<a href="'+it.u+'"><b style="background:'+it.bg+';color:'+it.c+'">'+it.p+'</b><span>'+esc(it.t)+(it.d?'<small>'+esc(it.d)+'</small>':'')+'</span></a>';}).join('');}
      res.classList.add('on');
    }
    function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
    q.addEventListener('input',run);
    q.addEventListener('focus',run);
    q.addEventListener('keydown',function(e){
      var items=[].slice.call(res.querySelectorAll('a'));
      if(e.key==='ArrowDown'){sel=Math.min(sel+1,items.length-1);e.preventDefault();}
      else if(e.key==='ArrowUp'){sel=Math.max(sel-1,0);e.preventDefault();}
      else if(e.key==='Enter'){if(items[sel<0?0:sel])location.href=items[sel<0?0:sel].href;return;}
      else if(e.key==='Escape'){res.classList.remove('on');return;}
      items.forEach(function(a,i){a.classList.toggle('sel',i===sel);});
    });
    document.addEventListener('click',function(e){if(!e.target.closest('.search'))res.classList.remove('on');});
    document.querySelectorAll('.qchips button').forEach(function(b){b.addEventListener('click',function(){q.value=b.textContent;q.focus();run();});});
    document.addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==q){e.preventDefault();q.focus();}});
  }
})();
