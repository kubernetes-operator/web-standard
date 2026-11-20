/* 실제 빌드/정적 화면 검사. API는 브라우저에서만 mock하며 운영 서버에 접속하지 않는다. */
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || '../../pangyo/node_modules/playwright');
const root = path.resolve(__dirname, '..');
const workspace = path.dirname(root);
const releaseMode = process.env.WEB_STANDARD_RELEASE === '1';
const releaseNames = {'/operating/':'canggu','/velero/':'gimpo','/bali/':'bali','/demo-app/':'bali','/pangyo/':'pangyo','/seoul/':'seoul','/seongnam/':'seongnam','/tashkent/static/':'tashkent'};
const mounts = [
 ['/demo-app/', 'bali/demo-app/web/build'], ['/operating/', 'canggu/web/dist'], ['/velero/', 'gimpo/frontend/dist'], ['/bali/', 'bali/demo-app/web/build'],
 ['/pangyo/', 'pangyo/apps/web/dist'], ['/seoul/', 'seoul/apps/k8s-cluster-monitor/frontend/static'],
 ['/seongnam/', 'seongnam/dashboard'], ['/tashkent/static/', 'tashkent/3d-model-factory/portal/app/static'],
 ['/standard/', 'web-standard'],
];
const mime = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.webmanifest':'application/manifest+json'};
const fixture = {'/samsung/': 'samsung.html', '/samsung/settings':'samsung-settings.html', '/tashkent/': 'tashkent.html'};
const server = http.createServer((req,res) => {
 try {
  const pathname = decodeURIComponent(new URL(req.url,'http://local').pathname);
  let file;
  if (fixture[pathname]) file = path.join(root,'.local/fixtures',fixture[pathname]);
  else {
   const mount = mounts.find(([prefix]) => pathname.startsWith(prefix));
   if (!mount) { res.writeHead(404);res.end();return; }
   const base = path.resolve(workspace,mount[1]);
   file = path.resolve(base,pathname.slice(mount[0].length) || 'index.html');
   if (!file.startsWith(base+path.sep) && file !== base) throw Error('invalid path');
   if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file=path.join(file,'index.html');
   if (!fs.existsSync(file) && !path.extname(file)) file=path.join(base,'index.html');
   if (releaseMode && releaseNames[mount[0]]) {
    const relative=pathname.slice(mount[0].length) || 'index.html';
    const dir=path.join(root,'.local/release',releaseNames[mount[0]]);
    const prefix=mount[0]==='/tashkent/static/'?'static/':'';
    const candidates=[path.join(dir,'payload',prefix+relative),path.join(dir,'original',prefix+relative)];
    file=candidates.find(f=>fs.existsSync(f)&&fs.statSync(f).isFile()) || path.join(dir,'payload/index.html');
   }
  }
  res.writeHead(200,{'Content-Type':mime[path.extname(file)] || 'application/octet-stream'});res.end(fs.readFileSync(file));
 } catch (_) { res.writeHead(404);res.end(); }
});
const samples = [ ['bali','/bali/','input#username'],['canggu','/operating/','.login input'],['gimpo','/velero/overview','.el-main'],['samsung','/samsung/','.auth-card'],['seongnam','/seongnam/','.topbar'],['seoul','/seoul/','.topbar'],['tashkent','/tashkent/','input[name="name"]'] ];
async function mock(context) {
 await context.route('**/*', async route => {
  const url=new URL(route.request().url());
  if(url.hostname!=='127.0.0.1') return route.abort();
  if (!url.pathname.includes('/api/') && !url.pathname.startsWith('/api')) return route.continue();
  let data=[];let status=200;
  if(url.pathname==='/velero/api/auth/ui/session') data={username:'ui-test',role:'admin',pages:['overview','health','backups','restores','schedules','storage','repositories','settings','users'],availablePages:{overview:'개요',health:'상태 점검',backups:'백업',restores:'복구',schedules:'스케줄',storage:'스토리지',repositories:'리포지토리',settings:'개인 설정',users:'사용자 관리'},canManageUsers:true,passwordMinLength:8};
  else if(url.pathname==='/velero/api/overview') data={backups:{total:0,completed:0,recent:[]},restores:{total:0,completed:0},schedules:{total:0},storage:{total:0,available:0},errors:[]};
  else if(url.pathname==='/samsung/api/auth/ui/session') data={username:'ui-test',role:'admin',pages:['flows','policies','settings','users'],availablePages:{flows:'트래픽 흐름',policies:'정책',settings:'개인 설정',users:'사용자 관리'},canManageUsers:true,passwordMinLength:4,supportsUsernameChange:true};
  else if(url.pathname.match(/^\/(bali|demo-app)\/api\/auth\/ui\/session$/)) data={username:'ui-test',role:'admin',pages:['notes','settings','users'],availablePages:{notes:'메모',settings:'개인 설정',users:'사용자 관리'},canManageUsers:true,passwordMinLength:8};
  else if(url.pathname==='/api/auth/ui/session') data={username:'ui-test',role:'admin',pages:['products','new','presets','debug','settings','users'],availablePages:{products:'제품',new:'새 제품',presets:'프리셋',debug:'진단',settings:'개인 설정',users:'사용자 관리'},canManageUsers:true,passwordMinLength:8};
  else if(url.pathname.endsWith('/api/auth/ui/session')) data={username:'ui-test',role:'viewer',pages:['overview','settings'],availablePages:{overview:'개요',resources:'리소스',settings:'개인 설정',users:'사용자 관리'},canManageUsers:false,passwordMinLength:6};
  else if(url.pathname.endsWith('/auth/providers')) data={local:true,registration:'open'};
  else if(url.pathname.endsWith('/api/v1/account')) {status=401;data={error:'unauthorized'};}
  else if(url.pathname.endsWith('/server-status')) data={phase:'Ready',serverVersion:'test',plugins:[]};
  else if(url.pathname.includes('/health')) { status=503;data={error:'local UI fixture'}; }
  else if(url.pathname.includes('auth/login')) data=url.pathname.startsWith('/operating/') ? {token:'ui-test',user:{username:'ui-test',role:'view',scope_type:'all',scope_ref:''}} : {access_token:'ui-test',username:'ui-test'};
  else if(url.pathname.endsWith('/api/notes/') && route.request().method()==='POST') data={id:1,content:JSON.parse(route.request().postData()).content,created_at:'2026-11-17T00:00:00Z'};
  else if(url.pathname.includes('/session') || url.pathname.includes('/auth/me')) { status=401;data={detail:'UI test'}; }
  else if(url.pathname.includes('/cron/')) data={nextRuns:[],description:'test'};
  return route.fulfill({status,contentType:'application/json',body:JSON.stringify(data)});
 });
}
(async()=> {
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const base='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const out=path.join(root,releaseMode?'.local/validation/release-screenshots':'.local/validation/screenshots');fs.mkdirSync(out,{recursive:true});
 const report=[];
 try {
  for(const mode of [{theme:'light',width:1440},{theme:'dark',width:1440},{theme:'light',width:375},{theme:'dark',width:375}]) {
   for(const [name,url,ready] of samples) {
    const context=await browser.newContext({viewport:{width:mode.width,height:900},colorScheme:mode.theme,locale:'ko-KR'});
    await mock(context);
    await context.addInitScript(()=>localStorage.setItem('memonest.helpShown','1'));
    const page=await context.newPage();const errors=[];page.on('pageerror',err=>errors.push(String(err)));
    await page.goto(base+(releaseMode&&name==='bali'?'/demo-app/':url));await page.locator(ready).first().waitFor();await page.waitForTimeout(150);
    if(['bali','canggu','samsung','seongnam','seoul'].includes(name)){await page.locator('.ws-auth-card').waitFor();const metrics=await page.locator('.ws-auth-card').evaluate(e=>({width:Math.round(e.getBoundingClientRect().width),radius:getComputedStyle(e).borderRadius,input:getComputedStyle(e.querySelector('input:not([type=hidden])')).height}));assert.equal(metrics.width,mode.width===375?335:420,name+' common login width');assert.equal(metrics.radius,'16px',name+' common radius');assert.equal(metrics.input,'44px',name+' common input');}
    if(['gimpo','tashkent'].includes(name)){await page.locator('.ws-shell-header').waitFor();assert.equal(Math.round((await page.locator('.ws-shell-header').boundingBox()).height),64);if(mode.width===375){await page.locator('.ws-shell-menu-toggle').click();await page.locator('.ws-shell-sidebar').waitFor();assert.equal(Math.round((await page.locator('.ws-shell-sidebar').boundingBox()).width),248);await page.keyboard.press('Escape');}else assert.equal(Math.round((await page.locator('.ws-shell-sidebar').boundingBox()).width),248);}
    const result=await page.evaluate(()=>({
     bg:getComputedStyle(document.body).backgroundColor,
     token:getComputedStyle(document.documentElement).getPropertyValue('--ws-bg').trim(),
     font:getComputedStyle(document.body).fontFamily,
     scope:document.documentElement.className,
     overflow:document.documentElement.scrollWidth>innerWidth+1,
    }));
    assert.match(result.token,mode.theme==='dark'?/^#121212$/:/^#fff(?:fff)?$/,name+' theme token');
    assert.equal(result.bg,mode.theme==='dark'?'rgb(18, 18, 18)':'rgb(255, 255, 255)',name+' body theme');
    assert.match(result.font,/system-ui/,name+' common font');
    assert.equal(errors.length,0,name+' runtime errors: '+errors.join('\n'));
    await page.screenshot({path:path.join(out,`${name}-${mode.theme}-${mode.width}.png`),fullPage:true});
    report.push({name,...mode,...result});
    console.log('OK screen',name,mode.theme,mode.width,result.overflow?'(horizontal overflow)':'');
    await context.close();
   }
  }
  fs.writeFileSync(path.join(root,releaseMode?'.local/validation/release-browser.json':'.local/validation/browser.json'),JSON.stringify(report,null,2));
  // 카탈로그: 명시적 테마가 OS보다 우선, 저장·키보드 포커스·dialog 복귀.
  let context=await browser.newContext({colorScheme:'dark'});await mock(context);
  let page=await context.newPage();await page.goto(base+'/standard/examples/catalog.html');
  await page.selectOption('[data-ws-theme-select]','light');await page.reload();
  assert.equal(await page.locator('html').getAttribute('data-ws-theme'),'light');
  await page.locator('#open-dialog').click();assert(await page.locator('dialog').isVisible());
  await page.keyboard.press('Escape');assert(!(await page.locator('dialog').isVisible()));
  assert(await page.locator('#open-dialog').evaluate(e=>e===document.activeElement));
  await page.locator('#name').focus();assert.notEqual(await page.locator('#name').evaluate(e=>getComputedStyle(e).outlineStyle),'none');
  await context.close();console.log('OK catalog theme persistence, focus, dialog');
  // bali 실제 React UI의 mock 로그인과 메모 저장.
  context=await browser.newContext({colorScheme:'dark'});await mock(context);page=await context.newPage();
  await page.goto(base+(releaseMode?'/demo-app/':'/bali/'));await page.locator('#username').fill('ui-test');await page.locator('#password').fill('local-test');
  await page.getByRole('button',{name:'로그인',exact:true}).click();await page.locator('textarea').fill('공통 UI 저장 확인');
  await page.getByRole('button',{name:/저장/}).click();await page.getByText('공통 UI 저장 확인',{exact:true}).waitFor();
  await page.locator('.ws-account-menu:visible summary').click();await page.getByRole('button',{name:'로그아웃'}).click();await page.locator('#username').waitFor();await context.close();console.log('OK bali mocked login/save/logout');
  // canggu 실제 로그인·읽기 전용 화면·비밀번호 변경 창·로그아웃(mock API).
  context=await browser.newContext({colorScheme:'light'});await mock(context);page=await context.newPage();
  await page.goto(base+'/operating/');await page.getByPlaceholder('아이디').fill('ui-test');await page.getByPlaceholder('비밀번호',{exact:true}).fill('local-test');
  await page.getByRole('button',{name:'로그인',exact:true}).click();await page.getByText(/ui-test.*읽기전용/).waitFor();
  await page.locator('.ws-account-menu:visible summary').click();await page.getByRole('button',{name:'비밀번호 변경',exact:true}).click();await page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'}).waitFor();
  await page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'}).getByRole('button',{name:'취소',exact:true}).click();await page.locator('.ws-account-menu:visible summary').click();await page.getByRole('button',{name:'로그아웃',exact:true}).click();await page.locator('.login').waitFor();await context.close();console.log('OK canggu mocked login/modal/logout');
  // 공통 개인 설정: 불일치는 요청하지 않고, 실제 계약의 세 필드만 보낸다.
  context=await browser.newContext({colorScheme:'dark'});await mock(context);await context.addInitScript(()=>localStorage.setItem('canggu_token','ui-test'));
  await context.route('**/api/auth/me',route=>route.fulfill({contentType:'application/json',body:JSON.stringify({username:'ui-test',role:'admin',scope_type:'cluster',scope_ref:''})}));
  const catalog={overview:'개요',resources:'리소스',operations:'운영',activity:'활동',backup:'백업·복구',access:'접근 발급',settings:'개인 설정',users:'사용자 관리'};
  await context.route('**/api/auth/ui/session',route=>route.fulfill({contentType:'application/json',body:JSON.stringify({username:'ui-test',role:'admin',pages:Object.keys(catalog),availablePages:catalog,canManageUsers:true,passwordMinLength:6})}));
  let passwordRequests=[];let created=[];const users=[{username:'ui-test',role:'admin',pages:null,scope_type:'cluster',scope_ref:''}];
  await context.route('**/api/auth/ui/password',route=>{passwordRequests.push(JSON.parse(route.request().postData()));return route.fulfill({contentType:'application/json',body:'{"ok":true}'});});
  await context.route('**/api/auth/users',route=>{if(route.request().method()==='POST'){const body=JSON.parse(route.request().postData());created.push(body);users.push({...body});return route.fulfill({contentType:'application/json',body:'{"ok":true}'});}return route.fulfill({contentType:'application/json',body:JSON.stringify(users)});});
  page=await context.newPage();await page.goto(base+'/operating/');await page.locator('.ws-shell-nav-bottom').getByRole('button',{name:'개인 설정',exact:true}).click();
  let panel=page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'});
  await panel.getByLabel('현재 비밀번호',{exact:true}).fill('current-test');await panel.getByLabel('새 비밀번호',{exact:true}).fill('new-test-123');await panel.getByLabel('새 비밀번호 확인',{exact:true}).fill('different-test');
  await panel.getByRole('button',{name:'변경 사항 저장'}).click();assert.equal(passwordRequests.length,0);await panel.getByText('새 비밀번호가 일치하지 않습니다.').waitFor();
  await panel.getByLabel('새 비밀번호 확인',{exact:true}).fill('new-test-123');await panel.getByRole('button',{name:'변경 사항 저장'}).click();await panel.getByText('비밀번호가 변경되었습니다.').waitFor();assert.deepEqual(passwordRequests,[{current_password:'current-test',new_password:'new-test-123',confirm_password:'new-test-123'}]);
  await panel.getByRole('tab',{name:'사용자 관리'}).click();panel=page.getByRole('dialog',{name:'사용자 관리 · 페이지 권한'});
  await panel.getByLabel('아이디',{exact:true}).fill('new-reader');await panel.getByLabel('초기 비밀번호',{exact:true}).fill('new-test-123');await panel.getByLabel('비밀번호 확인',{exact:true}).fill('mismatch-test');await panel.getByRole('button',{name:'계정 추가',exact:true}).click();assert.equal(created.length,0);
  await panel.getByLabel('비밀번호 확인',{exact:true}).fill('new-test-123');await panel.getByLabel('리소스',{exact:true}).check();await panel.getByRole('button',{name:'계정 추가',exact:true}).click();await panel.getByText('새 계정이 추가되었습니다.').waitFor();assert.equal(created[0].role,'viewer');assert.deepEqual(created[0].pages.sort(),['resources','settings']);
  await page.screenshot({path:path.join(out,'platform-user-permissions-dark.png'),fullPage:true});await page.keyboard.press('Escape');await context.close();console.log('OK common password confirmation, new account and explicit page grants');
  // Element Plus Dialog + body에 표시되는 Select 팝업의 Dark 토큰 확인.
  context=await browser.newContext({colorScheme:'dark',viewport:{width:375,height:900}});await mock(context);page=await context.newPage();
  await page.goto(base+'/velero/schedules');await page.getByRole('button',{name:'스케줄 생성'}).click();await page.getByRole('dialog').waitFor();
  const dialog=await page.locator('.el-dialog').boundingBox();assert(dialog.width<=375,'mobile dialog width');
  assert.equal(await page.locator('.el-dialog').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(18, 18, 18)');
  const selects=page.locator('.el-dialog .el-select');if(await selects.count()) { await selects.first().click();await page.locator('.el-select__popper:visible').first().waitFor();assert.equal(await page.locator('.el-select__popper:visible').first().evaluate(e=>getComputedStyle(e).getPropertyValue('--ws-bg').trim()),'#121212');await page.keyboard.press('Escape'); }
  await page.getByRole('button',{name:'취소',exact:true}).click();await page.getByRole('dialog').waitFor({state:'hidden'});await context.close();console.log('OK gimpo mobile Dark dialog/popup/cancel');
  // 실제 정적 앱의 계정 메뉴에서 같은 native password dialog를 연다.
  for(const name of ['seongnam','seoul']) {
    context=await browser.newContext({colorScheme:'dark',viewport:{width:375,height:900}});await mock(context);page=await context.newPage();
    await context.route('**/api/**',route=>{
      const url=new URL(route.request().url());let data=[];
      if(url.pathname.endsWith('/auth/me')) data={data:{username:'ui-test'}};
      else if(url.pathname.endsWith('/session')&&!url.pathname.endsWith('/ui/session')) data={username:'ui-test'};
      else if(url.pathname.endsWith('/ui/session')) data={username:'ui-test',role:'admin',pages:['overview','health','settings','users'],availablePages:{overview:'개요',health:'헬스',settings:'개인 설정',users:'사용자 관리'},canManageUsers:true,passwordMinLength:8};
      else if(url.pathname.endsWith('/schedule')) data={cron:null,enabled_domains:[]};
      else if(url.pathname.includes('/clusters')) data={data:[]};
      return route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(data)});
    });
    await page.goto(base+'/'+name+'/');await page.locator('.ws-account-menu:visible summary').waitFor();await page.locator('.ws-account-menu:visible summary').click();await page.locator('.ws-account-dropdown').getByRole('button',{name:'비밀번호 변경'}).click();
    const dialog=page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'});await dialog.waitFor();assert.equal(await dialog.locator('input[type=password]').count(),3,name+' password fields');
    assert((await dialog.boundingBox()).width<=343,name+' mobile password width');
    await dialog.locator('input[type=password]').nth(0).fill('current-test');await dialog.locator('input[type=password]').nth(1).fill('new-test-123');await dialog.locator('input[type=password]').nth(2).fill('different-123');
    await dialog.getByRole('button',{name:'변경 사항 저장'}).click();assert(await dialog.getByText(/일치하지/).isVisible());
    await page.screenshot({path:path.join(out,name+'-password-dark.png'),fullPage:true});await page.keyboard.press('Escape');await dialog.waitFor({state:'hidden'});await context.close();console.log('OK '+name+' account menu / password mismatch / Escape');
  }
  context=await browser.newContext({colorScheme:'dark',viewport:{width:375,height:900}});await mock(context);page=await context.newPage();await page.goto(base+'/samsung/settings');
  const samsungDialog=page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'});await samsungDialog.waitFor();assert.equal(await samsungDialog.locator('input[type=password]:visible').count(),3);await page.screenshot({path:path.join(out,'samsung-password-dark.png'),fullPage:true});await samsungDialog.getByRole('button',{name:'취소',exact:true}).click();await context.close();console.log('OK samsung common password dialog');
  fs.writeFileSync(path.join(root,releaseMode?'.local/validation/release-browser.json':'.local/validation/browser.json'),JSON.stringify(report,null,2));
 } finally {await browser.close();server.close();}
})().catch(error=>{console.error(error);server.close();process.exitCode=1;});
