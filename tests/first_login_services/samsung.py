os.environ.update(DASHBOARD_CREDENTIALS_PATH='/tmp/auth.json',DASHBOARD_USERNAME='fixture',DASHBOARD_PASSWORD=pw)
from k8s_traffic_operator.dashboard.app import app,auth
import base64
async def test():
 async def login(password):
  _,h=await request('/login',dict(username='fixture',password=password),expect=302,form=True)
  return cookie(h)
 t=await login(pw)
 print('login ok')
 for token in [t,{'authorization':'Basic '+base64.b64encode(('fixture:'+pw).encode()).decode()}]:
  await request('/',token=token,expect=303)
  await request('/api/flows',token=token,expect=403)
  await request('/api/auth/users',token=token,expect=403)
 assert b'firstLogin(' in (await request('/first-login',token=t))[0]
 await request('/api/auth/ui/password',change(pw,pw),t,400)
 await request('/api/auth/ui/password',change(),t)
 await request('/api/auth/ui/session',token=t,expect=401)
 await request('/api/auth/users',token=await login(fresh))
 admin=await login(fresh)
 await request('/api/auth/users',dict(username='new',password=pw,role='viewer',pages=[]),admin)
 _,h=await request('/login',dict(username='new',password=pw),expect=302,form=True)
 await request('/api/flows',token=cookie(h),expect=403)
 auth.reset_store_cache()
 await login(fresh)
 print('SAMSUNG OK')
asyncio.run(test())