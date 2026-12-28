// Accounts: the sign up / sign in screens, the news files behind them, and syncing what each reader has read and saved.
// The key below is Supabase's publishable key. It is meant to be public: the database rules decide what it can reach.
window.Acct=(function(){
const URL_='https://fwxncilukkoyfyifnzje.supabase.co',KEY='sb_publishable_NMa_BhWW4CGoJdaYrs8H7w_Gv3hPhcR';
const EMAIL=false; // email and password sign in: turn on once Supabase has an email sender (custom SMTP), or new readers get no confirmation email
const AUTH='dn-auth',DATA='dn-data',MIN=8;
const root=document.documentElement,gate=document.getElementById('gate'),home=location.origin+location.pathname;
const sb=supabase.createClient(URL_,KEY,{auth:{storageKey:AUTH,flowType:'implicit'}});
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const get=k=>{try{return localStorage.getItem(k)}catch(e){return null}};
let user=null,google=false,mode='up',email='',started=false,leaving=false,onIn=()=>{};

const MSG={invalid_credentials:'That email and password don\'t match. Try again, or reset your password.',
 email_not_confirmed:'Confirm your email first. The link is in the message we sent you.',
 user_already_exists:'There is already an account with that email. Sign in instead.',email_exists:'There is already an account with that email. Sign in instead.',
 weak_password:'Choose a stronger password. Longer is better.',same_password:'That is your current password. Choose a different one.',
 email_address_invalid:'That email address doesn\'t look right.',email_address_not_authorized:'We can\'t send email to that address yet. Try again later.',
 over_email_send_rate_limit:'Too many emails sent just now. Wait a few minutes and try again.',over_request_rate_limit:'Too many tries. Wait a few minutes and try again.',
 signup_disabled:'New accounts are closed right now.',otp_expired:'That link has expired or was already used. Ask for a new one.'};
const why=e=>MSG[e&&e.code]||(e&&(e.name==='AuthRetryableFetchError'||!navigator.onLine)?'Can\'t connect. Check your internet and try again.':'Something went wrong. Try again in a moment.');

const G='<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.7 1.2 9.2 3.6l6.9-6.9C35.9 2.4 30.5 0 24 0 14.6 0 6.5 5.4 2.6 13.2l8 6.2C12.4 13.7 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M47 24.6c0-1.6-.2-3.1-.4-4.6H24v9h12.9c-.6 3-2.3 5.5-4.8 7.2l7.7 6C44.4 38 47 31.8 47 24.6z"/><path fill="#FBBC05" d="M10.5 28.6a14.5 14.5 0 0 1 0-9.2l-8-6.2a24 24 0 0 0 0 21.6l8-6.2z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.7-6c-2.2 1.5-5 2.3-8.2 2.3-6.3 0-11.6-4.2-13.5-9.9l-8 6.2C6.5 42.6 14.6 48 24 48z"/></svg>';
const mailF=()=>'<label for="gEmail">Email</label><input id="gEmail" name="email" type="email" autocomplete="email" inputmode="email" autocapitalize="off" required value="'+esc(email)+'">';
const passF=(isNew,l)=>'<label for="gPass">'+l+'</label><div class="pw"><input id="gPass" name="password" type="password" autocomplete="'+(isNew?'new':'current')+'-password" required'+(isNew?' minlength="'+MIN+'" aria-describedby="gHint"':'')+'><button type="button" data-g="show" aria-pressed="false" aria-controls="gPass">Show</button></div>'+(isNew?'<p class="hint" id="gHint">At least '+MIN+' characters</p>':'');
const goog=()=>google||!EMAIL?'<button type="button" class="btn2 goog" data-g="google">'+G+'Continue with Google</button>'+(EMAIL?'<div class="or"><span>or use email</span></div>':''):'';
const form=h=>EMAIL?'<form>'+h+'</form>':'';
const legal='<p class="legal">By signing up you confirm you are 18 or older and accept the <a href="privacy.html">privacy notes</a>.</p>';
const VIEW={
 up:()=>['Create your account','The day\'s news in ten minutes, every morning.',goog()+form(mailF()+passF(true,'Password')+'<button class="btn">Sign up</button>')+legal+'<p class="alt">Have an account? <button data-g="in">Sign in</button></p>'],
 in:()=>['Sign in','Welcome back.',goog()+form(mailF()+passF(false,'Password')+'<button class="btn">Sign in</button>')+(EMAIL?'<p class="alt"><button data-g="forgot">Forgot password?</button></p>':'')+'<p class="alt">New here? <button data-g="up">Create an account</button></p>'],
 forgot:()=>['Reset password','We\'ll email you a link to choose a new one.','<form>'+mailF()+'<button class="btn">Send the link</button></form><p class="alt"><button data-g="in">Back to sign in</button></p>'],
 reset:()=>['New password','Choose a new password for your account.','<form>'+passF(true,'New password')+'<button class="btn">Save password</button></form>'],
 sent:()=>['Check your email','','<p class="big">If <b>'+esc(email)+'</b> can be used, a link is on its way. Open it, then come back here and sign in.</p><p class="hint">Nothing after a few minutes? Look in spam. If you already have an account, just sign in.</p><button class="btn" data-g="in">Go to sign in</button>'],
 sentReset:()=>['Check your email','','<p class="big">If there is an account for <b>'+esc(email)+'</b>, a reset link is on its way.</p><p class="hint">Nothing after a few minutes? Look in spam.</p><button class="btn2" data-g="in">Back to sign in</button>']};
function show(m,err){mode=m;const v=VIEW[m]();root.dataset.auth='out';
  gate.innerHTML='<div class="gin"><span class="wm" aria-label="Daily News">Daily<i></i>News</span><h1 tabindex="-1">'+v[0]+'</h1>'+(v[1]?'<p class="dek">'+v[1]+'</p>':'')+'<p class="gerr" role="alert">'+esc(err||'')+'</p>'+v[2]+'</div>';
  gate.scrollTop=0}
const fail=t=>{gate.querySelector('.gerr').textContent=t};
gate.addEventListener('click',async e=>{const b=e.target.closest('[data-g]');if(!b)return;const g=b.dataset.g,f=document.getElementById('gEmail');if(f)email=f.value.trim();
  if(g==='show'){const p=document.getElementById('gPass'),on=p.type==='password';p.type=on?'text':'password';b.textContent=on?'Hide':'Show';b.setAttribute('aria-pressed',on);return}
  if(g==='google'){b.disabled=true;const {error}=await sb.auth.signInWithOAuth({provider:'google',options:{redirectTo:home}});if(error){b.disabled=false;fail(why(error))}return}
  show(g);gate.querySelector('h1').focus()});
gate.addEventListener('submit',async e=>{e.preventDefault();const f=e.target,b=f.querySelector('.btn'),pass=f.password?f.password.value:'',l=b.textContent;
  if(f.email)email=f.email.value.trim();fail('');b.disabled=true;b.textContent='One moment…';
  let r;
  try{
    if(mode==='up'){r=await sb.auth.signUp({email,password:pass,options:{emailRedirectTo:home}});if(!r.error&&!r.data.session)return show('sent')}
    else if(mode==='in')r=await sb.auth.signInWithPassword({email,password:pass});
    else if(mode==='forgot'){r=await sb.auth.resetPasswordForEmail(email,{redirectTo:home});if(!r.error)return show('sentReset')}
    else if(mode==='reset'){r=await sb.auth.updateUser({password:pass});if(!r.error){mode='in';return enter(r.data.user)}}
  }catch(x){r={error:x}}
  if(r.error){b.disabled=false;b.textContent=l;fail(why(r.error))}});

// signed in
function wipe(){try{Object.keys(localStorage).filter(k=>k.startsWith('dn.')&&k!=='dn.prefs').forEach(k=>localStorage.removeItem(k))}catch(e){}
  return window.caches?caches.delete(DATA).catch(()=>{}):Promise.resolve()}
async function enter(u){if(started||mode==='reset')return;started=true;user=u||{};
  const was=get('dn.uid');if(was&&user.id&&was!==user.id)await wipe(); // someone else's reading on this device
  if(user.id)try{localStorage.setItem('dn.uid',user.id)}catch(e){}
  delete root.dataset.auth;gate.innerHTML='';onIn()}
function start(cb){onIn=cb;
  const hash=new URLSearchParams(location.hash.slice(1)),bad=hash.get('error_code')||hash.get('error');
  if(hash.get('type')==='recovery')mode='reset';
  sb.auth.onAuthStateChange((ev,s)=>setTimeout(()=>{ // never await Supabase inside this callback
    if(ev==='PASSWORD_RECOVERY'){mode='reset';return show('reset')}
    if(ev==='SIGNED_IN'&&s)return enter(s.user);
    if(ev==='SIGNED_OUT'&&started&&!leaving)location.reload()},0));
  sb.auth.getSession().then(({data,error})=>{
    if(data.session)return mode==='reset'?show('reset'):enter(data.session.user);
    // offline with an expired token: the sign-in is still on the device, so show the last edition
    if(get(AUTH)&&(!navigator.onLine||(error&&error.name==='AuthRetryableFetchError'))){let u=null;try{u=JSON.parse(get(AUTH)).user}catch(e){}return enter(u)}
    if(bad)history.replaceState(null,'',location.pathname);
    show(bad||get('dn.uid')||get('dnKnown')?'in':'up',bad?why({code:bad}):'');
    fetch(URL_+'/auth/v1/settings',{headers:{apikey:KEY}}).then(r=>r.json()).then(j=>{if(j.external&&j.external.google&&!google){google=true;const f=document.getElementById('gEmail');
      if((mode==='up'||mode==='in')&&f&&!f.value)show(mode,gate.querySelector('.gerr').textContent)}}).catch(()=>{})})}

// one news file: 'today', 'search' or an edition date. Keeps a copy for reading offline.
async function file(path,fresh){const k=new URL('_data/'+path,home).href;
  try{const {data,error}=await sb.from('files').select('data').eq('path',path).maybeSingle();
    if(error)throw error;if(!data)throw Error('missing');
    if(window.caches)caches.open(DATA).then(c=>c.put(k,new Response(JSON.stringify(data.data)))).catch(()=>{});
    return data.data}
  catch(e){const c=!fresh&&window.caches&&await caches.match(k);if(c)return c.json();throw e}}

// reading state: `io.read()` gives this device's state, `io.write(s)` applies the merged one
let io=null,timer,busy=false,again=false,lastSent='';
const uniq=(a,b,n)=>[...new Set([...(a||[]),...(b||[])])].slice(-n);
function merge(l,r){const pick=(k,n)=>!l[k+'At']?uniq(r[k],l[k],n):(r[k+'At']||0)>l[k+'At']?r[k]||[]:l[k]||[];
  const saved=pick('saved',2000),all=Object.assign({},r.savedStories,l.savedStories),savedStories={};saved.forEach(id=>{if(all[id])savedStories[id]=all[id]});
  return {read:uniq(r.read,l.read,800),seen:uniq(r.seen,l.seen,3000),skip:pick('skip',800),skipAt:Math.max(l.skipAt||0,r.skipAt||0),saved,savedAt:Math.max(l.savedAt||0,r.savedAt||0),savedStories}}
async function sync(){if(!io||!user||!user.id||!navigator.onLine)return;if(busy){again=true;return}busy=true;clearTimeout(timer);
  try{const {data,error}=await sb.from('user_state').select('data').maybeSingle();
    if(!error){const remote=data?data.data:{},m=merge(io.read(),remote);io.write(m);
      const t=JSON.stringify(m);if(t!==lastSent){const w=await sb.from('user_state').upsert({user_id:user.id,data:m,updated_at:new Date().toISOString()});if(!w.error)lastSent=t}}}
  catch(e){}finally{busy=false;if(again){again=false;later()}}}
function later(){clearTimeout(timer);timer=setTimeout(sync,4000)}
document.addEventListener('visibilitychange',()=>{if(io)sync()});

async function out(){leaving=true;await sync();await sb.auth.signOut({scope:'local'}).catch(()=>{});await wipe();try{localStorage.setItem('dnKnown','1')}catch(e){}location.reload()}
async function remove(){leaving=true;const {error}=await sb.rpc('delete_my_account');if(error){leaving=false;throw error}
  await sb.auth.signOut({scope:'local'}).catch(()=>{});await wipe();location.reload()}
return {start,file,later,out,remove,email:()=>user&&user.email||'',sync:x=>{io=x;return sync()}};
})();
