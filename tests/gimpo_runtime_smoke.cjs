const {spawn}=require('node:child_process'),{once}=require('node:events'),assert=require('node:assert/strict');
(async()=>{
 const child=spawn(process.execPath,['/fixture.cjs'],{stdio:['ignore','pipe','pipe'],env:{...process.env,WS_GIMPO_ROOT:'/app'}});let errors='';child.stderr.on('data',data=>errors+=data);
 try{
  const base=await new Promise((resolve,reject)=>{let output='';child.stdout.on('data',data=>{output+=data;const m=output.match(/URL (http:\/\/127\.0\.0\.1:\d+)/);if(m)resolve(m[1]);});child.once('exit',code=>reject(new Error('fixture exit '+code+' '+errors)));setTimeout(()=>reject(new Error('startup timeout')),10000).unref();});
  async function request(path,method='GET',body,cookie){const headers={};if(body!==undefined)headers['Content-Type']='application/json';if(cookie)headers.Cookie=cookie;return fetch(base+'/velero'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),redirect:'manual'});}
  assert.equal((await request('/overview')).status,302);assert.equal((await request('/login')).status,200);
  const account={username:'runtime-admin',password:'runtime-fixture-password',confirm_password:'runtime-fixture-password',canggu_username:'canggu-fixture',canggu_password:'canggu-fixture-password'};
  assert.equal((await request('/api/auth/bootstrap','POST',account)).status,200);let response=await request('/api/auth/login','POST',account);assert.equal(response.status,200);const admin=response.headers.get('set-cookie').split(';')[0];
  response=await request('/api/overview','GET',undefined,admin);assert.equal(response.status,200);const overview=await response.json();assert.equal(overview.backups.total,10);assert.equal(overview.backups.recent.length,8);assert(!JSON.stringify(overview).includes('privateFixture'));
  assert.equal((await request('/api/backups','POST',{name:'runtime-backup',spec:{}},admin)).status,201);
  assert.equal((await request('/api/auth/users','POST',{username:'reader',password:'reader-fixture-password',pages:['backups']},admin)).status,200);
  response=await request('/api/auth/login','POST',{username:'reader',password:'reader-fixture-password'});assert.equal(response.status,200);const reader=response.headers.get('set-cookie').split(';')[0];
  assert.equal((await request('/api/backups','GET',undefined,reader)).status,200);assert.equal((await request('/api/overview','GET',undefined,reader)).status,403);assert.equal((await request('/api/backups','POST',{name:'forbidden',spec:{}},reader)).status,403);assert.equal((await request('/api/auth/users','GET',undefined,reader)).status,403);
  assert.equal((await request('/api/auth/ui/password','POST',{current_password:'reader-fixture-password',new_password:'changed-fixture-password',confirm_password:'changed-fixture-password'},reader)).status,200);
  assert.equal((await request('/api/auth/ui/session','GET',undefined,reader)).status,401);assert.equal((await request('/api/auth/ui/session','GET',undefined,admin)).status,200);
  console.log('OK gimpo baseline runtime / bootstrap / original backup API / overview projection / grants / password / session isolation');
 }finally{if(child.exitCode===null){const stopped=once(child,'exit');child.kill('SIGTERM');await stopped;}}
})().catch(error=>{console.error(error);process.exitCode=1;});
