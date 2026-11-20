/* 실제 원본 업무 라우트 + 실제 인증/파일 저장 + fake Kubernetes client. 운영 설정 파일을 로드하지 않는다. */
const path=require('node:path'),fs=require('node:fs'),os=require('node:os'),http=require('node:http');
const base=process.env.WS_GIMPO_ROOT||path.resolve(__dirname,'../../gimpo');const directory=fs.mkdtempSync(path.join(os.tmpdir(),'ws-gimpo-browser-'));
process.env.STATIC_DIR=path.join(base,'frontend/dist');process.env.LOG_LEVEL='silent';process.env.RESTORE_TEST_SCHEDULER='off';
const rows={backups:Array.from({length:10},(_,i)=>({apiVersion:'velero.io/v1',kind:'Backup',metadata:{name:'fixture-backup-'+i,namespace:'velero',creationTimestamp:new Date(Date.UTC(2026,0,i+1)).toISOString()},spec:{privateFixture:'not-on-overview',includedNamespaces:['fixture']},status:{phase:'Completed'}})),restores:[],schedules:[],backupstoragelocations:[{metadata:{name:'fixture-storage'},spec:{default:true},status:{phase:'Available'}}],volumesnapshotlocations:[],backuprepositories:[],podvolumebackups:[],podvolumerestores:[],datauploads:[],datadownloads:[],serverstatusrequests:[]};
const clone=x=>JSON.parse(JSON.stringify(x));const missing=()=>{throw Object.assign(new Error('fixture not found'),{code:404,statusCode:404});};
const customObjects={
 async listNamespacedCustomObject({plural}){return {items:clone(rows[plural]||[])};},
 async getNamespacedCustomObject({plural,name}){return clone((rows[plural]||[]).find(x=>x.metadata.name===name)||missing());},
 async createNamespacedCustomObject({plural,body}){const row=clone(body);row.metadata.creationTimestamp=new Date().toISOString();row.status=plural==='serverstatusrequests'?{phase:'Processed',serverVersion:'fixture-version',plugins:[]}:{phase:'Completed'};(rows[plural]??=[]).push(row);return clone(row);},
 async deleteNamespacedCustomObject({plural,name}){rows[plural]=(rows[plural]||[]).filter(x=>x.metadata.name!==name);return {};},
 async replaceNamespacedCustomObject({plural,name,body}){rows[plural]=(rows[plural]||[]).filter(x=>x.metadata.name!==name);rows[plural].push(clone(body));return clone(body);},
 async patchNamespacedCustomObject({plural,name,body}){const row=(rows[plural]||[]).find(x=>x.metadata.name===name)||missing();Object.assign(row,body);return clone(row);},
};
function mock(module,exports){const filename=require.resolve(path.join(base,'backend/dist',module));require.cache[filename]={id:filename,filename,loaded:true,exports};}
mock('k8s/client',{customObjects,coreV1:{async listNamespace(){return {items:[{metadata:{name:'fixture'},status:{phase:'Active'}}]};},async readNamespacedConfigMap(){return missing();}},appsV1:{},batchV1:{},k8s:{PatchStrategy:{MergePatch:'application/merge-patch+json'}},rawGet:async uri=>uri==='/api/v1'?{resources:[{name:'pods',kind:'Pod',namespaced:true}]}:{groups:[]}});
mock('health/checks',{buildHealthReport:async()=>({overall:'ok',checkedAt:new Date().toISOString(),counts:{ok:1,warn:0,fail:0},checks:[{id:'fixture',category:'fixture',name:'fixture',status:'ok',message:'fixture-only'}],schedules:[]})});
(async()=>{
 const {buildServer}=require(path.join(base,'backend/dist/server'));const {AuthError}=require(path.join(base,'backend/dist/access/web_access'));
 const app=await buildServer({storePath:path.join(directory,'accounts.json'),prefix:'/velero',verifyAdmin:async(name,password)=>{if(name!=='canggu-fixture'||password!=='canggu-fixture-password')throw new AuthError(403,'fixture denied');}});await app.ready();
 const proxy=http.createServer((request,response)=>{if(request.url==='/velero'||request.url.startsWith('/velero/'))request.url=request.url.slice('/velero'.length)||'/';app.routing(request,response);});
 await new Promise(resolve=>proxy.listen(0,'127.0.0.1',resolve));console.log('URL http://127.0.0.1:'+proxy.address().port);
 let stopped=false;async function stop(){if(stopped)return;stopped=true;await new Promise(resolve=>proxy.close(resolve));await app.close();fs.rmSync(directory,{recursive:true,force:true});}
 process.on('SIGTERM',()=>stop().then(()=>process.exit(0)).catch(error=>{console.error(error);process.exit(1);}));
})().catch(error=>{console.error(error);fs.rmSync(directory,{recursive:true,force:true});process.exitCode=1;});
