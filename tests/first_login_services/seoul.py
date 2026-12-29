os.environ['MONITOR_DB_PATH']='/tmp/test.db'
from app import auth
from app.api import routes_auth
app=FastAPI()
app.include_router(routes_auth.router,prefix='/api')
from app.api import routes_runs
app.include_router(routes_runs.router,prefix='/api')
async def test():
 async def login(password):
  res,h=await request('/api/login',dict(username=auth.DEFAULT_USERNAME,password=password))
  return res,cookie(h)
 res,t=await login(auth.DEFAULT_PASSWORD)
 assert res['mustChangePassword']
 for path in ['/api/users','/api/ui/users','/api/runs']:await request(path,token=t,expect=403)
 await request('/api/auth/password',{},t,403,method='PUT')
 await request('/api/ui/password',change(auth.DEFAULT_PASSWORD,auth.DEFAULT_PASSWORD),t,400)
 await request('/api/ui/password',change(auth.DEFAULT_PASSWORD),t)
 await request('/api/session',token=t,expect=401)
 res,t=await login(fresh)
 await request('/api/users',token=t)
 await request('/api/runs',token=t)
 await request('/api/ui/users',dict(username='new',password=pw,role='viewer',pages=[]),t,201)
 _,h=await request('/api/login',dict(username='new',password=pw))
 await request('/api/runs',token=cookie(h),expect=403)
 auth.ensure_seed(auth.get_db())
 await login(fresh)
 print('SEOUL OK')
asyncio.run(test())