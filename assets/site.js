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
    pre.appendChild(b);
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
