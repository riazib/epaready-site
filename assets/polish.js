(function(){
var d=document,h=d.querySelector('header');
d.documentElement.classList.add('js');
function onScroll(){if(h)h.classList.toggle('scrolled',scrollY>8);if(bar){var hero=d.querySelector('.hero2,.lp-hero');var past=hero?hero.getBoundingClientRect().bottom<0:scrollY>500;var c=d.getElementById('contact')||d.getElementById('book');var near=c&&c.getBoundingClientRect().top<innerHeight;var ck;try{ck=localStorage.getItem('epa_cookie_choice')}catch(e){ck='x'}bar.classList.toggle('show',past&&!near&&!!ck)}}
var bar=d.createElement('div');bar.className='mcta';bar.setAttribute('aria-label','Quick actions');
bar.innerHTML='<a class="btn lem" href="/#contact?type=call">Free 20-min call</a><a class="btn onf" href="/#contact?type=brochure">Brochure</a>';
d.body.appendChild(bar);
addEventListener('scroll',onScroll,{passive:true});onScroll();
if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver' in window))return;
var els=d.querySelectorAll('main h2, main .card, main .lp-card, main .fcard, main .lcard, main .pk, main .lp-list');
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
els.forEach(function(el,i){var r=el.getBoundingClientRect();if(r.top<innerHeight){return}el.classList.add('rv');el.style.transitionDelay=(i%3*70)+'ms';io.observe(el)});
})();
