// Run only in an isolated network namespace with disposable local fixture accounts.
// Ports 8000..8005: Bali, Canggu, Gimpo, Samsung, Seoul, Seongnam (in order).
if(process.env.WS_ISOLATED_E2E !== '1') throw Error('Requires disposable first-login fixtures')
const {chromium}=require('playwright'),assert=require('assert/strict')
const cases=[
['bali','/demo-app/','browser-personal','personal-fixture-password','api/notes/','access_token'],
['canggu','/operating/','fixture','temporary-fixture','api/clusters','canggu_token'],
['gimpo','/velero/','browser-admin','admin-fixture-password','api/backups'],
['samsung','/traffic-dashboard/','browser-primary','primary-fixture-password','api/flows'],
['seoul','/','admin','password','api/runs'],
['seongnam','/','admin','password','api/v1/clusters','session_token']]
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.WS_CHROMIUM || undefined,args:['--no-sandbox','--disable-dev-shm-usage']})
await Promise.all(cases.map(async([name,base,user,pass,path,key],i)=>{
 const page=await browser.newPage({viewport:{width:1366,height:900}})
 const origin='http://127.0.0.1:'+(8000+i)
 page.setDefaultTimeout(5500)
 let stage='open'
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message.slice(0,90)))
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+new URL(r.url()).pathname)})
 const read=()=>page.evaluate(async({path,key})=>(await fetch(path,{headers:key?{authorization:'Bearer '+localStorage.getItem(key)}:{}})).status,{path:base+path,key})
 try{
 await page.goto(origin+base,{waitUntil:'domcontentloaded'})
 if(i===2){await page.locator('#canggu-user').waitFor();
  await page.fill('#canggu-user','canggu-fixture');await page.fill('#canggu-password','canggu-fixture-password')
  await page.fill('#username',user);await page.fill('#password',pass);await page.fill('#confirm-password',pass);await page.click('#submit')
  await page.locator('#proof').waitFor({state:'hidden'})
 }
 const login=async secret=>{
  await page.locator(i===0?'#username':'form:visible input:not([type=hidden]):visible').first().fill(user)
  const password=page.locator(i===0?'#password':'form:visible input[type=password]:visible').first()
  await password.fill(secret);await password.press('Enter')
 }
 stage='initial';await login(pass)
 const gate=page.getByText(/최초 로그인.*비밀번호 변경/).first()
 await gate.waitFor()
 assert.equal(await read(),403)
 assert.equal(await page.locator('nav:visible, .ws-shell-nav:visible').count(),0)
 stage='reload';await page.reload({waitUntil:'domcontentloaded'});await gate.waitFor()
 await page.setViewportSize({width:375,height:812})
 assert.equal(await read(),403)
 const fields=page.locator('form:visible input[type=password]:visible')
 assert.equal(await fields.count(),3)
 stage='change'
 const fresh='Changed-fixture-129!'
 await fields.nth(0).fill(pass);await fields.nth(1).fill(fresh);await fields.nth(2).fill('invalid-value');await fields.nth(2).press('Enter')
 await page.getByText(/새 비밀번호가 일치하지 않습니다/).first().waitFor()
 assert.equal(await read(),403)
 await fields.nth(2).fill(fresh);await fields.nth(2).press('Enter')
 await gate.waitFor({state:'hidden'})
 stage='relogin';await login(fresh)
 await page.waitForTimeout(1300)
 assert.equal(await read(),200)
 assert.equal(await gate.isVisible(),false)
 assert.equal(await page.locator('form:visible input[type=password]:visible').count(),0)
 assert(!errors.some(a=>a.includes('clusters//')))
 console.log(name,'OK',new URL(page.url()).pathname,errors.filter(a=>!/^40[13]/.test(a)).slice(-3))
 }catch(e){console.log(name,stage,e.message.slice(0,145),new URL(page.url()).pathname,errors.slice(-6),'browser check failed');process.exitCode=1}
}))
await browser.close()
})()
