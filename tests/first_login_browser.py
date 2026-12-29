"""Offline Chromium contract test. Mount generated dist at /dist, with no network."""
import json
from pathlib import Path
import subprocess
import tempfile

fixture = """
<script>
let pending=true;
window.fetch=async function(url,options){
  if(!url.startsWith('BASE/api/auth/'))throw Error('prefix');
  if(url.endsWith('/status'))return Response.json({mustChangePassword:pending});
  if(url.endsWith('/ui/password')){
    const body=JSON.parse(options.body);
    if(body.current_password!=='fixture-current'||body.new_password!=='fixture-next'||body.confirm_password!==body.new_password)throw Error('payload');
    pending=false;
    return Response.json({reauthenticate:true});
  }
  throw Error('unexpected request');
}
</script>"""
probe = """
<script>
window.onload=async function(){
  const el=id=>document.getElementById(id);
  const check=ok=>{if(!ok)throw Error('assertion failed')};
  const wait=()=>new Promise(r=>setTimeout(r,50));
  await wait();
  check(el('access-form').getClientRects().length===0);
  check(el('first-change').getClientRects().length>0);
  check(document.documentElement.scrollWidth<=window.innerWidth);
  el('current').value='fixture-current';
  el('replacement').value='fixture-next';
  el('repeat').value='fixture-mismatch';
  el('change-submit').click();
  await wait();
  check(pending&&el('change-error').textContent);
  el('repeat').value='fixture-next';
  el('change-submit').click();
  await wait();
  check(!pending&&el('first-change').hidden&&!el('access-form').hidden);
  check(!el('current').value&&!el('repeat').value&&!el('replacement').value);
  document.body.dataset.verified='yes';
};
</script>"""
dist=Path('/dist')
for prefix in ('','/velero'):
    if prefix:
        html=json.loads((dist/'server/gimpo-login.json').read_text()).replace('__PREFIX__',prefix)
    else:
        html=(dist/'server/web_login.html').read_text().replace('__PROJECT__','tashkent')
    html=html.replace('</head>', '<style>'+(dist/'web-standard.css').read_text()+'</style>'+fixture.replace('BASE',prefix)+'</head>')
    with tempfile.TemporaryDirectory() as directory:
        page=Path(directory)/'test.html'
        page.write_text(html.replace('</body>',probe+'</body>'))
        for width in (375,1440):
            result=subprocess.run(['/ms-playwright/chromium-1140/chrome-linux/chrome','--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--window-size='+str(width)+',900','--virtual-time-budget=2000','--dump-dom',page.as_uri()],capture_output=True,timeout=15)
            assert b'data-verified="yes"' in result.stdout,(result.returncode,result.stderr[-450:])
            print('OK',prefix or '/',width)
