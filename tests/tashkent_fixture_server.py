"""실제 생성 어댑터/템플릿, 임시 DB, 고정 가짜 관리자 확인만 사용하는 서버."""
from pathlib import Path
import socket
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.local/test-python-packages'))
from fastapi import FastAPI,Request,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine
import uvicorn
APP=Path(__file__).resolve().parents[2]/'tashkent/3d-model-factory/portal/app'
sys.path.insert(0,str(APP))
import web_access
# 테스트 중 운영 인증 서버나 제품 DB에 연결하지 않는다.
def verifier(username,password):
    if (username,password)!=('canggu-fixture','canggu-fixture-password'):
        raise web_access.bootstrap.BootstrapDenied('fixture')
with tempfile.TemporaryDirectory(prefix='ws-tashkent-auth-') as directory:
    engine=create_engine('sqlite:///'+directory+'/fixture.db',connect_args={'check_same_thread':False})
    app=FastAPI();store=web_access.install(app,engine,verifier=verifier)
    templates=Jinja2Templates(directory=str(APP/'templates'))
    app.mount('/static',StaticFiles(directory=str(APP/'static')),name='static')
    @app.get('/')
    def index(request:Request):return templates.TemplateResponse(request=request,name='index.html',context={'products':[]})
    @app.get('/settings')
    def settings(request:Request):return templates.TemplateResponse(request=request,name='settings.html',context={})
    @app.get('/presets')
    def presets(request:Request):return templates.TemplateResponse(request=request,name='presets.html',context={'presets':[]})
    @app.get('/healthz')
    def health():return {'status':'ok'}
    sock=socket.socket();sock.bind(('127.0.0.1',0));sock.listen(128)
    print('URL http://127.0.0.1:'+str(sock.getsockname()[1]),flush=True)
    try:uvicorn.Server(uvicorn.Config(app,log_level='warning')).run(sockets=[sock])
    finally:engine.dispose();sock.close()
