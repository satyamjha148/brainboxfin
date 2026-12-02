(function(){
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  function top0(){scrollTo({top:0,left:0,behavior:'instant'})}
  if(!location.hash)top0();
  addEventListener('beforeunload',top0);
  addEventListener('pageshow',function(e){if(e.persisted&&!location.hash)top0()});
  var d=document,root=d.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ambient shapes: gentle parallax ("gravity")
  var sh=[].slice.call(d.querySelectorAll('.ambient [data-par]'));
  if(sh.length&&!reduce){var pt=false;function par(){pt=false;var y=scrollY;sh.forEach(function(el){el.style.translate='0 '+(y*parseFloat(el.dataset.par)).toFixed(1)+'px'})}
    addEventListener('scroll',function(){if(!pt){pt=true;requestAnimationFrame(par)}},{passive:true});par()}
  // scroll progress
  var pg=d.createElement('div');pg.className='progress';d.body.appendChild(pg);
  function prog(){var h=root.scrollHeight-innerHeight;pg.style.transform='scaleX('+(h>0?scrollY/h:0)+')'}
  addEventListener('scroll',prog,{passive:true});prog();
  // hero parallax
  var hv=null;
  if(hv&&!reduce&&matchMedia('(hover:hover)').matches){hv.addEventListener('pointermove',function(e){var r=hv.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;hv.querySelectorAll('[data-p]').forEach(function(el){var k=+el.dataset.p;el.style.translate=(x*k)+'px '+(y*k)+'px'})})}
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
  // hero carousel: looping centered cards with side peek, auto, swipe, arrows
  var car=d.querySelector('.hcar');
  if(car){
    var tr=car.querySelector('.hc-track'),cs=[].slice.call(tr.children),n=cs.length,dots=car.querySelectorAll('.hc-dots button'),cur=0,timer,DUR=6500,sx=null,dx=0,moved=false,prevO=[];
    function render(first){
      cs.forEach(function(c,k){var o=((k-cur+n+1)%n)-1;c.classList.toggle('on',o===0);
        var jump=!first&&prevO[k]!==undefined&&Math.abs(o-prevO[k])>1;
        if(jump){c.style.transition='none';c.style.setProperty('--o',o);c.offsetWidth;c.style.transition=''}else c.style.setProperty('--o',o);
        prevO[k]=o;c.style.zIndex=o===0?3:2});
      dots.forEach(function(b,k){b.classList.toggle('on',k===cur);var f=b.firstChild;f.style.animation='none';f.offsetWidth;if(k===cur&&!reduce)f.style.animation='hcfill '+DUR+'ms linear forwards'})}
    function go(i){cur=(i+n)%n;render()}
    function auto(){clearInterval(timer);if(!reduce)timer=setInterval(function(){go(cur+1)},DUR)}
    car.querySelector('.prev').addEventListener('click',function(){go(cur-1);auto()});
    car.querySelector('.next').addEventListener('click',function(){go(cur+1);auto()});
    dots.forEach(function(b,i){b.addEventListener('click',function(){go(i);auto()})});
    cs.forEach(function(c,k){c.addEventListener('click',function(e){if(moved){e.preventDefault();return}if(!c.classList.contains('on')){e.preventDefault();go(k);auto()}})});
    car.addEventListener('mouseenter',function(){clearInterval(timer)});car.addEventListener('mouseleave',auto);
    tr.addEventListener('pointerdown',function(e){sx=e.clientX;dx=0;moved=false});
    addEventListener('pointermove',function(e){if(sx===null)return;dx=e.clientX-sx;if(Math.abs(dx)>8)moved=true});
    addEventListener('pointerup',function(){if(sx===null)return;var m=dx;sx=null;if(Math.abs(m)>50){go(cur+(m<0?1:-1));auto()}setTimeout(function(){moved=false},0)});
    tr.addEventListener('dragstart',function(e){e.preventDefault()});
    addEventListener('keydown',function(e){if(e.key==='ArrowRight'){go(cur+1);auto()}if(e.key==='ArrowLeft'){go(cur-1);auto()}});
    render(true);auto();
  }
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
    location.href='mailto:Contact@brainboxfin.com?subject='+encodeURIComponent('Enquiry from '+g('first')+' '+g('last'))+'&body='+encodeURIComponent(body)});
    var wb=d.querySelector('#cwa');
    if(wb)wb.addEventListener('click',function(e){e.preventDefault();var g=function(n){return f.elements[n].value.trim()};
      var m='Hi Brainbox Consultancy, this is '+(g('first')+' '+g('last')).trim()+(g('company')?' from '+g('company'):'')+'. '+g('message');
      open('https://wa.me/'+wa.dataset.number+'?text='+encodeURIComponent(m),'_blank','noopener')});}
})();
