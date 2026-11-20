/* 모의 API 없이 실제 생성 서버에서 최초 등록/로그인/설정/권한 동작 검증. */
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const assert=require('node:assert/strict');
const path=require('node:path');
const {chromium}=require('../../pangyo/node_modules/playwright');
const root=path.resolve(__dirname,'..');
(async()=>{
 const server=spawn('/ai/canggu/.venv/bin/python',[path.join(__dirname,'tashkent_fixture_server.py')],{stdio:['ignore','pipe','pipe']});
 let browser,debugPage;const errors=[];
 const errorOutput=[];server.stderr.on('data',data=>errorOutput.push(String(data)));
 try{
  const base=await new Promise((resolve,reject)=>{let output='';server.stdout.on('data',data=>{output+=data;const m=output.match(/URL (http:\/\/127\.0\.0\.1:\d+)/);if(m)resolve(m[1]);});server.once('exit',code=>reject(new Error('fixture server stopped '+code+' '+errorOutput.join(''))));setTimeout(()=>reject(new Error('fixture startup timeout')),15000).unref();});
  for(let i=0;i<50;i++){try{if((await fetch(base+'/healthz')).ok)break;}catch{}await new Promise(r=>setTimeout(r,100));}
  browser=await chromium.launch({headless:true,args:['--no-sandbox']});
  const context=await browser.newContext({viewport:{width:375,height:900},colorScheme:'dark'});
  const page=await context.newPage();debugPage=page;page.on('pageerror',error=>errors.push(String(error)));
  await page.goto(base+'/');await page.waitForURL('**/login');await page.getByRole('button',{name:'관리자 계정 만들기'}).waitFor({state:'visible'});
  assert.equal(Math.round((await page.locator('.ws-auth-card').boundingBox()).width),335);
  await page.getByLabel('canggu 관리자 아이디',{exact:true}).fill('canggu-fixture');await page.getByLabel('canggu 관리자 비밀번호',{exact:true}).fill('canggu-fixture-password');
  await page.getByLabel('아이디',{exact:true}).fill('browser-admin');await page.getByLabel('비밀번호',{exact:true}).fill('browser-test-password');await page.getByLabel('새 비밀번호 확인',{exact:true}).fill('different-password');
  await page.getByRole('button',{name:'관리자 계정 만들기'}).click();await page.getByText('새 비밀번호가 일치하지 않습니다.').waitFor();
  await page.getByLabel('새 비밀번호 확인',{exact:true}).fill('browser-test-password');await page.getByRole('button',{name:'관리자 계정 만들기'}).click();await page.getByText('관리자 계정이 생성되었습니다. 새 계정으로 로그인해 주세요.').waitFor();
  await page.getByLabel('아이디',{exact:true}).fill('browser-admin');await page.getByLabel('비밀번호',{exact:true}).fill('browser-test-password');await page.getByRole('button',{name:'로그인',exact:true}).click();await page.waitForURL(base+'/');
  await page.locator('.ws-shell-header').waitFor();assert.equal(Math.round((await page.locator('.ws-shell-header').boundingBox()).height),64);
  await page.getByRole('combobox',{name:'테마',exact:true}).selectOption('light');await page.waitForFunction(()=>document.documentElement.classList.contains('ws-theme-light'));await page.reload();await page.waitForFunction(()=>document.documentElement.classList.contains('ws-theme-light'));await page.getByRole('combobox',{name:'테마',exact:true}).selectOption('dark');
  await page.locator('.ws-shell-menu-toggle').click();await page.locator('.ws-shell-nav-bottom').getByRole('button',{name:'사용자 관리',exact:true}).click();
  const dialog=page.getByRole('dialog',{name:'사용자 관리 · 페이지 권한'});await dialog.waitFor();
  await dialog.getByLabel('아이디',{exact:true}).fill('browser-viewer');await dialog.getByLabel('초기 비밀번호',{exact:true}).fill('viewer-test-password');await dialog.getByLabel('비밀번호 확인',{exact:true}).fill('viewer-test-password');await dialog.getByLabel('프리셋',{exact:true}).check();await dialog.getByRole('button',{name:'계정 추가',exact:true}).click();await dialog.getByText('새 계정이 추가되었습니다.').waitFor();await page.keyboard.press('Escape');await page.waitForFunction(()=>{const node=document.activeElement;return node&&node.closest('.ws-shell-header')&&node.getClientRects().length&&!node.closest('[inert]');});
  await page.locator('.ws-shell-header summary').click();await page.getByRole('button',{name:'로그아웃',exact:true}).click();await page.waitForURL('**/login');
  await page.getByLabel('아이디',{exact:true}).fill('browser-viewer');await page.getByLabel('비밀번호',{exact:true}).fill('viewer-test-password');await page.getByRole('button',{name:'로그인',exact:true}).click();await page.waitForURL('**/presets');
  assert.equal(await page.evaluate(async()=> (await fetch('/api/auth/users')).status),403);assert.equal(await page.evaluate(async()=> (await fetch('/')).status),403);
  await page.locator('.ws-shell-menu-toggle').click();await page.getByRole('navigation',{name:'주 메뉴',exact:true}).getByRole('button',{name:'프리셋 관리',exact:true}).waitFor();assert.equal(await page.getByRole('navigation',{name:'주 메뉴',exact:true}).getByRole('button',{name:'제품 목록',exact:true}).count(),0);await page.keyboard.press('Escape');assert(await page.locator('.ws-shell-menu-toggle').evaluate(node=>node===document.activeElement));
  await page.locator('.ws-shell-header summary').click();await page.getByRole('button',{name:'비밀번호 변경',exact:true}).click();const password=page.getByRole('dialog',{name:'개인 설정 · 비밀번호 변경'});await password.waitFor();await password.getByLabel('현재 비밀번호',{exact:true}).fill('viewer-test-password');await password.getByLabel('새 비밀번호',{exact:true}).fill('viewer-updated-password');await password.getByLabel('새 비밀번호 확인',{exact:true}).fill('viewer-updated-password');await password.getByRole('button',{name:'변경 사항 저장'}).click();await password.getByText('비밀번호가 변경되었습니다. 다시 로그인해 주세요.').waitFor();
  await page.screenshot({path:path.join(root,'.local/validation/screenshots/tashkent-live-settings-dark.png'),fullPage:true});await password.getByRole('button',{name:'로그인 화면으로',exact:true}).click();await page.waitForURL('**/login');assert.deepEqual(errors,[]);
  console.log('OK tashkent real HTTP bootstrap / login / persisted theme / page grants / password / session invalidation / mobile shell');
  await context.close();
 }catch(error){console.error('browser page errors:',errors);if(debugPage)await debugPage.screenshot({path:path.join(root,'.local/validation/screenshots/tashkent-test-failure.png'),fullPage:true});throw error;}finally{if(browser)await browser.close();if(server.exitCode===null){const stopped=once(server,'exit');server.kill('SIGTERM');await stopped;}}
})().catch(error=>{console.error(error);process.exitCode=1;});
