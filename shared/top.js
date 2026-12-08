/* 리서치 공통 상단: 섹션 탭(.secnav / nav.nav)에서 지금 보고 있는 구역의 탭을 켭니다(스크롤 스파이).
   데일리 리포트의 section_nav.py 와 같은 동작. 버튼으로 된 탭(생활정보 분류)은 페이지가 직접 켜므로 건드리지 않습니다. */
(function(){
  function init(){
    var nav=document.querySelector('nav.secnav,nav.nav');if(!nav)return;
    var links=[].filter.call(nav.querySelectorAll('a[href^="#"]'),function(a){return document.getElementById(a.getAttribute('href').slice(1));});
    if(!links.length)return;
    var secs=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));}),cur=-1,lock=0,raf=0;
    function on(k){if(k===cur)return;cur=k;
      links.forEach(function(a,j){a.classList.toggle('on',j===k);if(j===k)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});
      var a=links[k];if(a&&nav.scrollWidth>nav.clientWidth){var x=a.offsetLeft-(nav.clientWidth-a.offsetWidth)/2;try{nav.scrollTo({left:x,behavior:'smooth'});}catch(e){nav.scrollLeft=x;}}}
    function spy(){raf=0;if(Date.now()<lock)return;var y=nav.getBoundingClientRect().bottom+24,k=0,j;
      for(j=0;j<secs.length;j++){if(secs[j].getClientRects().length&&secs[j].getBoundingClientRect().top<=y)k=j;}
      if(window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-4){for(j=secs.length-1;j>=0;j--){if(secs[j].getClientRects().length&&secs[j].getBoundingClientRect().top<window.innerHeight){k=Math.max(k,j);break;}}}
      on(k);}
    nav.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');var k=links.indexOf(a);if(k<0)return;on(k);lock=Date.now()+700;});
    function req(){if(!raf)raf=requestAnimationFrame(spy);}
    window.addEventListener('scroll',req,{passive:true});window.addEventListener('resize',req);
    spy();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
