/* 실제 Fastify/원자적 파일 저장. Kubernetes와 운영 계정에는 접근하지 않는다. */
const {test}=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const os=require('node:os');const path=require('node:path');
const Fastify=require('../../gimpo/node_modules/fastify');
// Compile the shared sources in isolation. Never test a stale consumer build.
function loadSharedAdapter(){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ws-adapter-'));
 try{
  const modules=path.resolve(__dirname,'../../gimpo/node_modules');
  fs.symlinkSync(modules,path.join(dir,'node_modules'),'dir');
  for(const [input,output] of [['node_auth.ts','web_access.ts'],['page-catalog.json','page-catalog.json'],['gimpo-login.json','login-template.json']]){
   fs.copyFileSync(path.resolve(__dirname,'../dist/server',input),path.join(dir,output));
  }
  require('node:child_process').execFileSync(process.execPath,[path.join(modules,'typescript/bin/tsc'),'--target','ES2022','--module','commonjs','--moduleResolution','node','--esModuleInterop','--resolveJsonModule','--skipLibCheck','--strict','web_access.ts'],{cwd:dir,stdio:'inherit'});
  return require(path.join(dir,'web_access.js'));
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
}
const {AccountStore,installWebAccess,AuthError,verifyCangguAdmin}=loadSharedAdapter();
const password='fixture-password-123';const body={username:'admin-fixture',password,confirm_password:password,canggu_username:'canggu-fixture',canggu_password:'canggu-fixture-password'};
async function fixture(t){
 const directory=fs.mkdtempSync(path.join(os.tmpdir(),'ws-gimpo-'));const app=Fastify();let verifies=0,reads=0,writes=0;
 const store=installWebAccess(app,{storePath:path.join(directory,'accounts.json'),verifyAdmin:async(name,secret)=>{verifies++;if(name!==body.canggu_username||secret!==body.canggu_password)throw new AuthError(403,'fixture denied');}});
 app.get('/api/backups',async()=>{reads++;return [{name:'fixture'}];});app.post('/api/backups',async()=>{writes++;return {ok:true};});app.get('/api/overview',async()=>({count:1}));app.get('/api/health/report',async()=>({ok:true}));
 t.after(async()=>{await app.close();fs.rmSync(directory,{recursive:true,force:true});});
 const request=(method,url,payload,cookie)=>app.inject({method,url,payload,headers:cookie?{cookie}:undefined});
 async function login(username=body.username,secret=password){const response=await request('POST','/api/auth/login',{username,password:secret});assert.equal(response.statusCode,200,response.body);return response.headers['set-cookie'].split(';')[0];}
 async function activate(name,initial){
  const cookie=await login(name,initial);
  assert.equal((await request('GET','/api/backups',undefined,cookie)).statusCode,403);
  const changed=await request('POST','/api/auth/ui/password',{current_password:initial,new_password:password,confirm_password:password},cookie);
  assert.equal(changed.statusCode,200,changed.body);
  return login(name);
 }
 async function setup(){
  const initial='temporary-fixture';
  const response=await request('POST','/api/auth/bootstrap',{...body,password:initial,confirm_password:initial});
  assert.equal(response.statusCode,200,response.body);
  return activate(body.username,initial);
 }
 return {app,store,request,login,setup,activate,directory,stats:()=>({verifies,reads,writes})};
}
test('bootstrap verifies Canggu, validates confirmation and only runs once',async t=>{
 const f=await fixture(t);
 assert.equal((await f.request('POST','/api/auth/bootstrap',{...body,confirm_password:'different-password'})).statusCode,400);assert.equal(f.stats().verifies,0);
 assert.equal((await f.request('POST','/api/auth/bootstrap',{...body,canggu_password:'incorrect'})).statusCode,403);assert.equal(f.store.requiresBootstrap(),true);
 await f.setup();assert.equal(f.store.requiresBootstrap(),false);
 assert.equal((await f.request('POST','/api/auth/bootstrap',{...body,username:'other-admin'})).statusCode,409);assert.equal(f.store.list().length,1);
});
test('concurrent first registration only creates one independent admin',async t=>{
 const f=await fixture(t);const results=await Promise.all([f.request('POST','/api/auth/bootstrap',body),f.request('POST','/api/auth/bootstrap',{...body,username:'second-fixture'})]);
 assert.deepEqual(results.map(r=>r.statusCode).sort(),[200,409]);assert.equal(f.store.list().length,1);
});
test('page grants block data and writes before business handlers run',async t=>{
 const f=await fixture(t),admin=await f.setup();
 assert.equal((await f.request('POST','/api/auth/users',{username:'reader',password:'initial-fixture',pages:['backups']},admin)).statusCode,200);
 const reader=await f.activate('reader','initial-fixture');assert.equal((await f.request('GET','/api/backups',undefined,reader)).statusCode,200);
 assert.equal((await f.request('POST','/api/backups',{name:'not-allowed'},reader)).statusCode,403);assert.equal(f.stats().writes,0);
 assert.equal((await f.request('GET','/api/overview',undefined,reader)).statusCode,403);assert.equal((await f.request('GET','/api/auth/users',undefined,reader)).statusCode,403);
 assert.equal((await f.request('PATCH','/api/auth/users/reader',{pages:[]},admin)).statusCode,200);
 assert.equal((await f.request('GET','/api/backups',undefined,reader)).statusCode,403);assert.equal(f.stats().reads,1);
 assert.deepEqual((await f.request('GET','/api/auth/ui/session',undefined,reader)).json().pages,['settings']);
});
test('password needs current and confirmation; all own sessions expire',async t=>{
 const f=await fixture(t),original=await f.setup(),second=await f.login();
 const change={current_password:password,new_password:'changed-fixture-password',confirm_password:'different-password'};
 assert.equal((await f.request('POST','/api/auth/ui/password',change,original)).statusCode,400);
 change.confirm_password=change.new_password;change.current_password='incorrect';assert.equal((await f.request('POST','/api/auth/ui/password',change,original)).statusCode,403);
 change.current_password=password;assert.equal((await f.request('POST','/api/auth/ui/password',change,original)).statusCode,200);
 assert.equal((await f.request('GET','/api/auth/ui/session',undefined,original)).statusCode,401);assert.equal((await f.request('GET','/api/auth/ui/session',undefined,second)).statusCode,401);
 assert.equal((await f.request('POST','/api/auth/login',{username:body.username,password})).statusCode,401);assert(await f.login(body.username,change.new_password));
});
test('role changes are immediate and last admin cannot be demoted',async t=>{
 const f=await fixture(t),admin=await f.setup();assert.equal((await f.request('PATCH','/api/auth/users/'+body.username,{role:'viewer',pages:[]},admin)).statusCode,409);
 await f.request('POST','/api/auth/users',{username:'other-admin',password:'initial-fixture',role:'admin',pages:[]},admin);const other=await f.activate('other-admin','initial-fixture');
 assert.equal((await f.request('PATCH','/api/auth/users/other-admin',{role:'viewer',pages:[]},admin)).statusCode,200);assert.equal((await f.request('GET','/api/auth/users',undefined,other)).statusCode,403);
});
test('existing sessions and account hashes persist across process reopen',async t=>{
 const directory=fs.mkdtempSync(path.join(os.tmpdir(),'ws-gimpo-reopen-')),file=path.join(directory,'accounts.json');let store=new AccountStore(file,async()=>{});
 t.after(()=>{store.close();fs.rmSync(directory,{recursive:true,force:true});});await store.bootstrap(body);const token=await store.login(body.username,password);store.close();store=new AccountStore(file,async()=>{throw Error('must not bootstrap again');});
 assert.equal(store.requiresBootstrap(),false);assert.equal(store.principal(token).role,'admin');assert.equal(store.principal(await store.login(body.username,password)).username,body.username);
 const buffers=[file,file+'-wal'].filter(fs.existsSync).map(file=>fs.readFileSync(file));assert(!Buffer.concat(buffers).includes(Buffer.from(password)));assert(!Buffer.concat(buffers).includes(Buffer.from(body.canggu_password)));
});
test('invalid names/grants/duplicates never create accounts',async t=>{
 const f=await fixture(t),admin=await f.setup();for(const extra of [{username:'bad/name',pages:[]},{username:'bad',pages:['unknown']},{username:'bad',pages:['users']}])assert.equal((await f.request('POST','/api/auth/users',{password,...extra},admin)).statusCode,400);
 assert.equal((await f.request('POST','/api/auth/users',{username:body.username,password},admin)).statusCode,409);assert.equal(f.store.list().length,1);
});
test('cookie, CSRF, login HTML and logout use the existing external prefix',async t=>{
 const f=await fixture(t),admin=await f.setup();const session=await f.request('POST','/api/auth/login',{username:body.username,password});assert.match(session.headers['set-cookie'],/HttpOnly; SameSite=Strict; Path=\/velero;/);
 const denied=await f.app.inject({method:'POST',url:'/api/auth/users',headers:{cookie:admin,origin:'https://untrusted.example'},payload:{username:'bad',password}});assert.equal(denied.statusCode,403);
 const html=await f.request('GET','/login');assert.equal(html.statusCode,200);assert(html.body.includes('/velero/ws-login.css'));assert(!html.body.includes('__PREFIX__'));
 assert.equal((await f.request('POST','/api/auth/logout',{},admin)).statusCode,200);assert.equal((await f.request('GET','/api/auth/ui/session',undefined,admin)).statusCode,401);
});
test('Canggu proof checks the current role, fixed host, timeout and no redirects',async t=>{
 const calls=[];let count=0;t.mock.method(global,'fetch',async(url,options)=>{calls.push({url,options});return new Response(JSON.stringify(count++===0?{token:'fixture-token',user:{role:'admin'}}:{username:'fixture-user',role:'viewer'}),{status:200});});
 await assert.rejects(()=>verifyCangguAdmin('fixture-user','fixture-password'),e=>e.statusCode===403);assert.equal(calls.length,2);assert.equal(calls[0].url,'http://canggu-hub.canggu-system.svc.cluster.local:8000/api/auth/login');assert.equal(calls[1].options.headers.Authorization,'Bearer fixture-token');assert.equal(calls[0].options.redirect,'error');assert(calls[0].options.signal);
});

test('overview-only permission cannot call detailed resource APIs',async t=>{
 const f=await fixture(t),admin=await f.setup();await f.request('POST','/api/auth/users',{username:'overview-reader',password:'initial-fixture',pages:['overview']},admin);
 const reader=await f.activate('overview-reader','initial-fixture');assert.equal((await f.request('GET','/api/overview',undefined,reader)).statusCode,200);assert.equal((await f.request('GET','/api/backups',undefined,reader)).statusCode,403);assert.equal((await f.request('GET','/api/health/report',undefined,reader)).statusCode,403);
});
test('failed atomic rename preserves the prior file and live session',async t=>{
 const f=await fixture(t),admin=await f.setup(),file=path.join(f.directory,'accounts.json'),before=fs.readFileSync(file);
 const mocked=t.mock.method(fs,'renameSync',()=>{throw Object.assign(new Error('fixture write failure'),{code:'EACCES'});});
 await assert.rejects(()=>f.store.create({username:'not-persisted',password,pages:[]}));mocked.mock.restore();
 assert.deepEqual(fs.readFileSync(file),before);assert.equal(f.store.list().length,1);assert.equal((await f.request('GET','/api/auth/ui/session',undefined,admin)).statusCode,200);
});
test('concurrent password change never leaves an old-password login session valid',async t=>{
 const f=await fixture(t);await f.setup();const token=await f.store.login(body.username,password),account=f.store.principal(token);
 const result=await Promise.allSettled([f.store.login(body.username,password),f.store.changePassword(account,{current_password:password,new_password:'raced-fixture-password',confirm_password:'raced-fixture-password'})]);
 assert.equal(result[1].status,'fulfilled');if(result[0].status==='fulfilled')assert.throws(()=>f.store.principal(result[0].value),error=>error.statusCode===401);
 assert.throws(()=>f.store.principal(token),error=>error.statusCode===401);assert(await f.store.login(body.username,'raced-fixture-password'));
});

test('first login is restricted across reloads until a different password is saved',async t=>{
 const f=await fixture(t);
 await f.request('POST','/api/auth/bootstrap',body);
 const login=await f.request('POST','/api/auth/login',{username:body.username,password});
 assert.equal(login.json().next,'/velero/login');
 assert.equal(login.json().mustChangePassword,true);
 const cookie=login.headers['set-cookie'].split(';')[0];
 const get=url=>f.request('GET',url,undefined,cookie);
 assert.equal((await get('/login')).statusCode,200);
 assert.equal((await get('/api/auth/status')).json().mustChangePassword,true);
 assert.equal((await get('/api/auth/ui/session')).json().pages,undefined);
 assert.equal((await get('/backups')).headers.location,'/velero/login');
 for(const url of ['/api/auth/users','/api/backups?x=1','/api/overview']){
  const denied=await get(url);
  assert.equal(denied.statusCode,403);
  assert.equal(denied.json().code,'PASSWORD_CHANGE_REQUIRED');
 }
 assert.equal((await f.request('POST','/api/backups',{},cookie)).statusCode,403);
 assert.equal(f.stats().writes+f.stats().reads,0);
 const reopened=new AccountStore(path.join(f.directory,'accounts.json'));
 assert.equal(reopened.principal(cookie.split('=')[1]).mustChangePassword,true);
 assert.equal((await f.request('POST','/api/auth/ui/password',{current_password:password,new_password:password,confirm_password:password},cookie)).statusCode,400);
 assert.equal((await get('/api/backups')).statusCode,403);
 const second=await f.login();
 const fresh='fresh-fixture-password';
 assert.equal((await f.request('POST','/api/auth/ui/password',{current_password:password,new_password:fresh,confirm_password:fresh},cookie)).statusCode,200);
 for(const old of [cookie,second])assert.equal((await f.request('GET','/api/backups',undefined,old)).statusCode,401);
 assert.equal((await f.request('POST','/api/auth/login',{username:body.username,password})).statusCode,401);
 assert.equal((await f.request('GET','/api/backups',undefined,await f.login(body.username,fresh))).statusCode,200);
});
test('legacy files without a marker keep passwords and access',async t=>{
 const f=await fixture(t);
 await f.store.bootstrap(body);
 const file=path.join(f.directory,'accounts.json'),legacy=JSON.parse(fs.readFileSync(file));
 delete legacy.users[0].mustChangePassword;
 fs.writeFileSync(file,JSON.stringify(legacy));
 const store=new AccountStore(file);
 assert.equal(store.principal(await store.login(body.username,password)).mustChangePassword,false);
 assert.equal(JSON.parse(fs.readFileSync(file)).users[0].password_hash,legacy.users[0].password_hash);
});
