(function(){
  var d=document,root=d.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  // nav state
  var nav=d.querySelector('.nav');
  function onScroll(){nav&&nav.classList.toggle('stuck',scrollY>20)}
  addEventListener('scroll',onScroll,{passive:true});onScroll();
  // drawer
  var bg=d.querySelector('.burger');
  if(bg){bg.addEventListener('click',function(){var o=root.classList.toggle('open');bg.setAttribute('aria-expanded',o)});
    d.querySelectorAll('.drawer a').forEach(function(a){a.addEventListener('click',function(){root.classList.remove('open')})});}
  // reveal on scroll (rect based: robust on refresh / restored scroll)
  var rv=[].slice.call(d.querySelectorAll('.rv')),tick=false;
  function reveal(){tick=false;var h=innerHeight*.94;rv=rv.filter(function(el){var r=el.getBoundingClientRect();if(reduce||r.top<h){el.classList.add('in');return false}return true});if(!rv.length){removeEventListener('scroll',req);removeEventListener('resize',req)}}
  function req(){if(!tick){tick=true;requestAnimationFrame(reveal)}}
  addEventListener('scroll',req,{passive:true});addEventListener('resize',req);addEventListener('load',reveal);reveal();setTimeout(reveal,400);
  // hero slides
  var sts=d.querySelectorAll('.slides-t .st'),sls=d.querySelectorAll('.hero-viz .sl'),dots=d.querySelectorAll('.dots button'),cur=0,timer;
  function go(i){cur=i;[sts,sls,dots].forEach(function(l){l.forEach(function(el,k){el.classList.toggle('on',k===i)})})}
  function auto(){clearInterval(timer);if(!reduce)timer=setInterval(function(){go((cur+1)%sts.length)},6500)}
  if(sts.length){dots.forEach(function(b,i){b.addEventListener('click',function(){go(i);auto()})});auto()}
  // count-up
  var cu=d.querySelectorAll('[data-count]');
  if(cu.length&&'IntersectionObserver' in window&&!reduce){
    var co=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;co.unobserve(e.target);
      var el=e.target,to=+el.dataset.count,from=+(el.dataset.from||0),t0=performance.now(),dur=1600;
      (function f(t){var p=Math.min(1,(t-t0)/dur),v=Math.round(from+(to-from)*(1-Math.pow(1-p,4)));el.textContent=v;if(p<1)requestAnimationFrame(f)})(t0)})},{threshold:.5});
    cu.forEach(function(el){co.observe(el)});
  }
  // card spotlight
  d.querySelectorAll('.card').forEach(function(c){c.addEventListener('pointermove',function(e){var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')})});
  // marquee duplicate
  d.querySelectorAll('.marquee div').forEach(function(m){m.innerHTML+=m.innerHTML});
  // whatsapp
  var wa=d.querySelector('.wa');
  if(wa){
    var cfg=wa.dataset,topic=d.body.dataset.topic;
    var msg=topic?('Hi Brainbox Consultancy, I would like to know more about '+topic+'.'):'Hi Brainbox Consultancy, I would like to know more about your services.';
    var link=wa.querySelector('.wa-btn');
    link.href='https://wa.me/'+cfg.number+'?text='+encodeURIComponent(msg);
    setTimeout(function(){wa.classList.add('show');setTimeout(function(){wa.classList.remove('show')},6500)},3500);
  }
  // contact form -> email draft
  var f=d.querySelector('#cform');
  if(f){f.addEventListener('submit',function(e){e.preventDefault();var g=function(n){return f.elements[n].value.trim()};
    var body='Name: '+g('first')+' '+g('last')+'\nEmail: '+g('email')+'\nPhone: '+g('phone')+'\nCompany: '+g('company')+'\n\n'+g('message');
    location.href='mailto:contact@brainboxfin.com?subject='+encodeURIComponent('Enquiry from '+g('first')+' '+g('last'))+'&body='+encodeURIComponent(body)});
    var wb=d.querySelector('#cwa');
    if(wb)wb.addEventListener('click',function(e){e.preventDefault();var g=function(n){return f.elements[n].value.trim()};
      var m='Hi Brainbox Consultancy, this is '+(g('first')+' '+g('last')).trim()+(g('company')?' from '+g('company'):'')+'. '+g('message');
      open('https://wa.me/'+wa.dataset.number+'?text='+encodeURIComponent(m),'_blank','noopener')});}
})();
