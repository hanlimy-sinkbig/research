/* 리서치 공통 잠금 (2026-12) — 포트폴리오 대시보드·고교 진학 가이드(비번1)와 야구 분석(따로, bb_pw_v1)이 씁니다.
   GitHub Pages 는 접속 제한이 없어서, 지킬 내용은 암호문(*.enc.json)으로만 올리고 브라우저에서 비밀번호로 풉니다.
   형식은 portfolio-data 매매일지 암호화와 같음: PBKDF2-SHA256(비밀번호, salt, iter) 64바이트 → 앞 32 암호 키 · 뒤 32 검증 키,
   HMAC-SHA256(암호 키, nonce‖블록번호) 키 스트림 XOR, tag = HMAC-SHA256(검증 키, nonce‖ct), gz=1 이면 gzip.
   비밀번호는 포트폴리오 매매일지와 같은 것 하나(비번1). 한 번 열면 이 기기 브라우저(localStorage pf_pw_v1)에 기억해
   포트폴리오·고교 진학이 함께 바로 열립니다. 여행 계획은 따로(비번2, trip_pw_v1). */
window.ResearchLock=(()=>{
  // 비번1(민감: 포트폴리오·고교 진학)만. 여행 계획 비번2(trip_pw_v1, 외부 공유용)는 읽지 않음
  const SAVE='pf_pw_v1', KEYS=[SAVE];
  const ls={get(k){try{return localStorage.getItem(k)}catch(e){return null}},set(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}}};
  const b64d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  const supported=()=>!!(window.crypto&&crypto.subtle&&typeof DecompressionStream!=='undefined');
  async function decrypt(j,pw){
    const cs=crypto.subtle,te=new TextEncoder();
    const base=await cs.importKey('raw',te.encode(pw),'PBKDF2',false,['deriveBits']);
    const bits=new Uint8Array(await cs.deriveBits({name:'PBKDF2',salt:b64d(j.salt),iterations:j.iter,hash:'SHA-256'},base,512));
    const ek=await cs.importKey('raw',bits.slice(0,32),{name:'HMAC',hash:'SHA-256'},false,['sign']);
    const mk=await cs.importKey('raw',bits.slice(32),{name:'HMAC',hash:'SHA-256'},false,['verify']);
    const nonce=b64d(j.nonce),ct=b64d(j.ct),tag=b64d(j.tag);
    const md=new Uint8Array(nonce.length+ct.length);md.set(nonce);md.set(ct,nonce.length);
    if(!await cs.verify('HMAC',mk,tag,md))throw new Error('비밀번호가 맞지 않아요');
    const n=Math.ceil(ct.length/32),ps=[];
    for(let i=0;i<n;i++){const m=new Uint8Array(nonce.length+4);m.set(nonce);new DataView(m.buffer).setUint32(nonce.length,i);ps.push(cs.sign('HMAC',ek,m))}
    const ks=await Promise.all(ps),pt=new Uint8Array(ct.length);
    for(let i=0;i<n;i++){const k=new Uint8Array(ks[i]);for(let b=0;b<32&&i*32+b<ct.length;b++)pt[i*32+b]=ct[i*32+b]^k[b]}
    if(!j.gz)return pt.buffer;
    return await new Response(new Blob([pt]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }
  // key: 기억 키. 기본은 비번1(pf_pw_v1). 다른 비밀번호를 쓰는 페이지(야구 분석 bb_pw_v1)는 자기 키만 씁니다
  const saved=(key)=>key&&key!==SAVE?[ls.get(key)].filter(Boolean):[...new Set(KEYS.map(k=>ls.get(k)).filter(Boolean))];
  const remember=(pw,key)=>ls.set(key||SAVE,pw);
  const forget=(key)=>ls.set(key||SAVE,null);
  const forgetAll=()=>KEYS.forEach(k=>ls.set(k,null));   // 이 기기에서 지우기
  /* gate(form, open): 기억한 비밀번호로 먼저 열어 보고, 안 되면 form(input[type=password] · button · .msg)으로 받습니다.
     open(pw) 가 성공하면 비밀번호를 기억하고 true, 틀리면 예외. 열리면 resolve. key: 기억 키(생략하면 비번1) */
  function gate(form,open,key){
    const inp=form.querySelector('input[type=password]'),btn=form.querySelector('button'),msg=form.querySelector('.msg');
    const say=(t,bad)=>{msg.textContent=t;msg.classList.toggle('bad',!!bad)};
    return new Promise(async done=>{
      if(!supported()){say('이 브라우저에서는 열 수 없어요 (최신 Safari·Chrome·Edge에서 열어 주세요).',true);form.hidden=false;return}
      for(const pw of saved(key)){try{await open(pw);remember(pw,key);return done(true)}catch(e){if(e&&e.offline){say(e.message,true);form.hidden=false;return}}}
      if(saved(key).length&&ls.get(key||SAVE))forget(key);
      form.hidden=false;
      form.onsubmit=async ev=>{ev.preventDefault();const pw=inp.value;if(!pw){inp.focus();return}
        btn.disabled=true;say('여는 중…');
        try{await open(pw);remember(pw,key);inp.value='';form.hidden=true;done(true)}
        catch(e){say((e&&e.message)||'열지 못했어요',true);inp.select()}
        finally{btn.disabled=false}};
      inp.focus();
    });
  }
  return{decrypt,supported,saved,remember,forget,forgetAll,gate};
})();
