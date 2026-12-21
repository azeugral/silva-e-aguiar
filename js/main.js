(function(){
  var d=document, root=d.documentElement;
  root.classList.add('js');

  /* nav sólida ao rolar + gaveta */
  var nav=d.querySelector('.nav'), menu=d.querySelector('.nav-menu'), gav=d.getElementById('gaveta');
  function onScroll(){nav.classList.toggle('solida',scrollY>40||!gav.hidden)}
  addEventListener('scroll',onScroll,{passive:true});onScroll();
  function fecha(){gav.hidden=true;menu.setAttribute('aria-expanded','false');onScroll()}
  menu.addEventListener('click',function(){var a=gav.hidden;gav.hidden=!a;menu.setAttribute('aria-expanded',String(a));onScroll()});
  gav.addEventListener('click',function(e){if(e.target.closest('a'))fecha()});
  addEventListener('keydown',function(e){if(e.key==='Escape'&&!gav.hidden)fecha()});

  /* hero: espera a marca e as fontes, depois estampa */
  var hero=d.querySelector('.hero');
  function inicia(){if(hero&&!hero.classList.contains('pronto'))requestAnimationFrame(function(){requestAnimationFrame(function(){hero.classList.add('pronto')})})}
  var imgs=[].slice.call(d.querySelectorAll('.marca img')).map(function(i){return i.decode?i.decode().catch(function(){}):0});
  Promise.all(imgs.concat(d.fonts?d.fonts.ready:[])).then(inicia);
  setTimeout(inicia,1200);

  /* entrada ao rolar: o centro entra primeiro */
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vis');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
  d.querySelectorAll('.sobe').forEach(function(el){
    var r=el.getBoundingClientRect(), c=Math.abs((r.left+r.width/2)-innerWidth/2)/innerWidth;
    el.style.setProperty('--d',(Math.min(c,.5)*.4).toFixed(2)+'s');io.observe(el);
  });

  /* formulário → WhatsApp do escritório */
  var form=d.getElementById('form');
  if(!form)return;
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var f=form.elements, nome=f.nome.value.trim(), erro=form.querySelector('.erro');
    if(!nome){erro.hidden=false;f.nome.focus();return}
    erro.hidden=true;
    var area=(form.querySelector('[name=area]:checked')||{}).value;
    var l=['Olá! Sou *'+nome+'* e gostaria de falar com o Silva e Aguiar Advogados.',''];
    if(area)l.push('*Assunto:* '+area);
    if(f.quem.value)l.push('*Falar com:* '+f.quem.value);
    if(f.cidade.value.trim())l.push('*Cidade:* '+f.cidade.value.trim());
    l.push('*Quando:* '+f.urg.value);
    if(f.txt.value.trim())l.push('','*O que aconteceu:* '+f.txt.value.trim());
    l.push('','(mensagem enviada pelo site)');
    window.open('https://wa.me/'+form.dataset.zap+'?text='+encodeURIComponent(l.join('\n')),'_blank','noopener');
  });
  form.elements.nome.addEventListener('input',function(){form.querySelector('.erro').hidden=true});
})();
