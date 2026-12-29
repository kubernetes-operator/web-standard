"""Offline Chromium integration checks for first-login UI entry points."""
from pathlib import Path
import json, subprocess, tempfile, ast
root=Path('/fixtures')
def read(name):return (root/name).read_text()
def section(name,start,stop):
    text=read(name)
    return text[text.index(start):text.index(stop,text.index(start))]
common=read('common.js').replace('export function','function')
probes={
'bali':"""const data=pending,active=true,apiClient={post:save},onLogout=()=>{};
function route(){"""+section('bali.jsx','if (!active) return;','if (!Array.isArray(data.pages)')+"""throw Error('business');}route();""",
'canggu':"""const api={session:async()=>pending,firstChange:body=>save('password',body),me:()=>{throw Error('business')}};
"""+section('canggu.tsx','async function checkedUser()', 'export default function App')+"""await checkedUser();""",
'samsung':"""firstLogin(body=>save('password',body),()=>{});""",
'seoul':"""const logout=()=>{};window.fetch=async(url,opts)=>save(url,JSON.parse(opts.body));
"""+section('seoul.js','function showApp(username, access)', '  currentUser = username;')+"""throw Error('business');}showApp('test',pending);""",
'seongnam':"""const API={auth:{me:async()=>({data:pending}),firstChange:body=>save('password',body)}};
"""+section('seongnam.js','async function boot()', '  allowedPages = Array.isArray')+"""throw Error('business');}await boot();"""
}
for name,gate in probes.items():
    if name=='samsung':
        assert ast.literal_eval(read('samsung.py').split(' = ',1)[1])==common
    else:
        assert read(name+'-gate.js').replace('export function','function')==common
    script="""
    window.onerror=(msg)=>document.body.setAttribute('why',msg);window.onunhandledrejection=e=>document.body.setAttribute('why',String(e.reason));(async()=>{
    const pending={username:'fixture',mustChangePassword:true};
    let called=0;
    async function save(url,data){
      if(!url.endsWith('password')||data.current_password!=='initial-value'||data.new_password!=='another-value'||data.confirm_password!==data.new_password)throw Error('payload');
      called++;
      throw Error('offline');
    }
    """+common+gate+"""
    const inputs=document.querySelectorAll('input');
    if(document.querySelector('#business')||inputs.length!==3||!inputs[0].getClientRects().length)throw Error('gate');
    inputs[0].value='initial-value';
    inputs[1].value='another-value';
    inputs[2].value='wrong-confirmation';
    const button=document.querySelector('button[type=submit]');
    button.click();
    if(called||!document.querySelector('[role=alert]').textContent)throw Error('mismatch');
    inputs[2].value=inputs[1].value;
    button.click();
    await new Promise(r=>setTimeout(r,25));
    if(called!==1||button.disabled||document.querySelector('#business'))throw Error('retry');
    document.body.dataset.verified='yes';
    })();
    """
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'first.html'
        p.write_text('<!doctype html><html class="ws-app"><meta charset="utf-8"><style>'+read('style.css')+'</style><body><div id="business"></div><script>'+script+'</script>')
        for width in (375,1440):
            result=subprocess.run(['/ms-playwright/chromium-1140/chrome-linux/chrome','--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--window-size='+str(width)+',900','--virtual-time-budget=1500','--dump-dom',p.as_uri()],capture_output=True,timeout=12)
            assert b'data-verified="yes"' in result.stdout,(name,width,result.stdout.split(b'<body')[-1][:200],result.stderr[-200:])
            print(name,width,'OK')
