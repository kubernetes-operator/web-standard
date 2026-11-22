/* 실제 운영 화면을 GET으로만 점검한다. 로그인/업무 쓰기는 실행하지 않는다. */
const fs=require('node:fs');const path=require('node:path');const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || '../../pangyo/node_modules/playwright');
const root=path.resolve(__dirname,'..');
const release=JSON.parse(fs.readFileSync(path.join(root,'.local/platform-release/release.json'),'utf8'));
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const results=[];const out=path.join(root,'.local/validation/live');fs.mkdirSync(out,{recursive:true});
 try{
  for(const item of release.filter(x=>x.project===x.name && (!process.env.LIVE_PROJECTS || process.env.LIVE_PROJECTS.split(',').includes(x.name)))){
   for(const mode of [{scheme:'light',width:1440},{scheme:'dark',width:375}]){
    const context=await browser.newContext({viewport:{width:mode.width,height:900},colorScheme:mode.scheme,locale:'ko-KR'});
    await context.route('**/*',route=> ['GET','HEAD','OPTIONS'].includes(route.request().method())?route.continue():route.abort());
    await context.addInitScript(()=>localStorage.setItem('memonest.helpShown','1'));
    const page=await context.newPage();const errors=[];const failed=[];const requests=[];
    page.on('pageerror',error=>errors.push(String(error)));
    page.on('response',response=> {if(new URL(response.url()).origin===new URL(item.url).origin && (response.request().resourceType()==='stylesheet' || response.request().resourceType()==='script'))requests.push({url:response.url(),status:response.status()});});
    page.on('requestfailed',request=>{if(new URL(request.url()).origin===new URL(item.url).origin && ['stylesheet','script'].includes(request.resourceType()))failed.push(request.url());});
    const url=new URL(item.url);url.searchParams.set('ws',item.revision.slice(0,12));
    let response;
    for(let attempt=0;attempt<3;attempt++){
     try{response=await page.goto(url.toString(),{waitUntil:'domcontentloaded',timeout:45000});break;}
     catch(error){if(attempt===2 || !/ERR_NETWORK_CHANGED|ERR_CONNECTION_RESET/.test(error.message))throw error;console.log('RETRY transient browser network',item.name,attempt+1);}
    }
    await page.waitForFunction(()=>getComputedStyle(document.documentElement).getPropertyValue('--ws-bg').trim().length>0,null,{timeout:45000});
    await page.locator('.ws-auth-card').waitFor();
    const card=await page.locator('.ws-auth-card').boundingBox();
    assert.equal(Math.round(card.width),mode.width===375?335:420,item.name+' common login geometry');
    await page.waitForTimeout(1200);
    const result=await page.evaluate(()=>({scope:document.documentElement.className,bg:getComputedStyle(document.body).backgroundColor,font:getComputedStyle(document.body).fontFamily,overflow:document.documentElement.scrollWidth>innerWidth+1,title:document.title}));
    assert.equal(response.status(),200,item.name+' HTTP');
    assert(result.scope.includes('ws-project-'+item.name),item.name+' root marker');
    assert.equal(result.bg,mode.scheme==='dark'?'rgb(18, 18, 18)':'rgb(255, 255, 255)',item.name+' theme');
    assert.match(result.font,/system-ui/,item.name+' common font');
    assert.equal(failed.length,0,item.name+' failed assets: '+failed.join(','));
    assert.equal(requests.filter(x=>x.status>=400).length,0,item.name+' missing assets');
    assert.equal(errors.length,0,item.name+' runtime: '+errors.join(','));
    await page.screenshot({path:path.join(out,item.name+'-'+mode.scheme+'.png'),fullPage:true});
    results.push({project:item.name,url:page.url(),status:response.status(),...mode,...result,assetCount:requests.length,errors});
    console.log('OK LIVE',item.name,mode.scheme,response.status(),result.overflow?'horizontal-overflow':'');
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(results,null,2));
    await context.close();
   }
  }
 }finally{await browser.close();}
 console.log('OK: selected production screen/theme checks passed');
})().catch(error=>{console.error(error);process.exitCode=1;});
