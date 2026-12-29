import asyncpg
from api import auth,access,dependencies
from api.routers import auth as routes,clusters
app=FastAPI()
app.include_router(routes.router,prefix='/api/v1/auth')
app.include_router(clusters.router,prefix='/api/v1/clusters')
async def test():
 pool=await asyncpg.create_pool(host='127.0.0.1',user='postgres',database='postgres',min_size=1,max_size=3)
 async def fixture():return pool
 dependencies.get_pool=fixture
 app.dependency_overrides[routes.get_pool]=fixture
 async with pool.acquire() as conn:
  schema=open('db/schema.py').read().split('CREATE TABLE IF NOT EXISTS users (')[1].split('"""')[0]
  await conn.execute('CREATE TABLE IF NOT EXISTS users ('+schema)
 await auth.ensure_seed(pool)
 await access.migrate(pool)
 async def login(name,password):
  data,_=await request('/api/v1/auth/login',dict(username=name,password=password))
  return bearer(data['data']['token'])
 for name,initial in [(auth.DEFAULT_USERNAME,auth.DEFAULT_PASSWORD),('viewer',pw)]:
  t=await login(name,initial)
  assert (await request('/api/v1/auth/me',token=t))[0]['data']['mustChangePassword']
  for path in ['/api/v1/clusters','/api/v1/auth/ui/users']:await request(path,token=t,expect=403)
  await request('/api/v1/auth/change-password',{},t,403)
  await request('/api/v1/auth/ui/password',change(initial,initial),t,400)
  await request('/api/v1/auth/ui/password',change(initial),t)
  await request('/api/v1/auth/me',token=t,expect=401)
  t=await login(name,fresh)
  assert 'pages' in (await request('/api/v1/auth/me',token=t))[0]['data']
  if name==auth.DEFAULT_USERNAME:
   await request('/api/v1/auth/ui/users',dict(username='viewer',password=pw,role='viewer',pages=['dashboard']),t)
   await auth.ensure_seed(pool)
   await login(name,fresh)
 await pool.close()
 print('SEONGNAM PG OK')
asyncio.run(test())