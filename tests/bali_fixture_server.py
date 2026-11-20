"""기준 Bali 컨테이너 안에서만 실행. 업무 DB 대신 전용 임시 SQLite를 주입한다."""
from pathlib import Path
import sys
import tempfile
import types
sys.path.insert(0,'/work')
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.staticfiles import StaticFiles
import uvicorn
with tempfile.TemporaryDirectory(prefix='ws-bali-') as directory:
    engine=create_engine('sqlite:///'+directory+'/fixture.db',connect_args={'check_same_thread':False})
    factory=sessionmaker(bind=engine,autoflush=False)
    module=types.ModuleType('database');module.engine=engine;module.SessionLocal=factory
    def get_db():
        with factory() as db:yield db
    module.get_db=get_db;sys.modules['database']=module
    from models.schemas import Base,User,Note
    from core.auth_service import hash_password
    from core import web_access
    Base.metadata.create_all(engine)
    with factory() as db:
        user=User(username='browser-admin',hashed_password=hash_password('browser-fixture-password'),is_active=True);db.add(user);db.flush()
        db.add(Note(content='preserved browser fixture note',user_id=user.id));db.commit()
    web_access.migrate(engine)
    with factory() as db:web_access.create(db,'browser-personal','personal-fixture-password','viewer',[])
    from main import app
    app.mount('/',StaticFiles(directory='/web',html=True),name='web')
    class PrefixProxy:
        async def __call__(self,scope,receive,send):
            if scope['type']=='http' and (scope['path']=='/demo-app' or scope['path'].startswith('/demo-app/')):
                scope=dict(scope);scope['path']=scope['path'][len('/demo-app'):] or '/';scope['raw_path']=scope['path'].encode()
            await app(scope,receive,send)
    print('READY',flush=True)
    try:uvicorn.run(PrefixProxy(),host='0.0.0.0',port=8000,log_level='warning')
    finally:engine.dispose()
