os.environ['CANGGU_DATABASE_URL']='sqlite:////tmp/auth.db'
from app.db import crud,session,models
from app.api import auth,live
from app.core import auth as a
session.init_db()
app=FastAPI()
app.include_router(auth.router)
from app.api import clusters
app.include_router(clusters.router)
async def test():
 salt=a.make_salt()
 with session.SessionLocal() as db:
  db.add(models.User(username='legacy',role='admin',salt=salt,pw_hash=a.hash_password(pw,salt)))
  db.commit()
 async def login(name,password):
  res,_=await request('/api/auth/login',dict(username=name,password=password))
  return bearer(res['token'])
 old=await login('legacy',pw)
 await request('/api/clusters',token=old)
 await request('/api/auth/users',dict(username='new',password=pw,role='admin',pages=[]),old)
 t=await login('new',pw)
 assert (await request('/api/auth/ui/session',token=t))[0]['mustChangePassword']
 for path in ['/api/auth/users','/api/clusters','/api/auth/me']:await request(path,token=t,expect=403)
 from unittest.mock import AsyncMock
 ws=AsyncMock()
 ws.query_params={'token':t['authorization'].split()[1]}
 await live.live_ws(ws)
 assert ws.close.await_args.kwargs['code']==4403
 await request('/api/auth/change-password',{},t,403)
 await request('/api/auth/ui/password',change(pw,pw),t,400)
 await request('/api/auth/ui/password',change(),t)
 await request('/api/clusters',token=t,expect=401)
 await request('/api/clusters',token=await login('new',fresh))
 print('CANGGU OK')
asyncio.run(test())