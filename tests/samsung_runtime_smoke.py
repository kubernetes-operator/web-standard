"""기준 운영 이미지 안에서 loopback/임시 파일만 쓰는 실제 HTTP 호환 검사."""
import http.cookiejar
import json
import os
import socket
import sys
sys.path.insert(0,'/app')
import tempfile
from threading import Thread
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener,HTTPCookieProcessor,Request,ProxyHandler
import uvicorn
with tempfile.TemporaryDirectory(prefix='ws-samsung-runtime-') as directory:
    os.environ['DASHBOARD_CREDENTIALS_PATH']=directory+'/fixture.json'
    os.environ['DASHBOARD_USERNAME']='runtime-primary';os.environ['DASHBOARD_PASSWORD']='runtime-fixture-password'
    os.environ['DASHBOARD_URL_PREFIX']=''
    from k8s_traffic_operator.dashboard import app as dashboard
    from k8s_traffic_operator.dashboard import auth
    from k8s_traffic_operator.dashboard.hubble_flows import FlowSummary
    old=auth.CredentialStore(os.environ['DASHBOARD_CREDENTIALS_PATH']);legacy=old.issue_session('runtime-primary')
    before=open(os.environ['DASHBOARD_CREDENTIALS_PATH'],'rb').read()
    auth.reset_store_cache();store=auth.get_store()
    assert open(os.environ['DASHBOARD_CREDENTIALS_PATH'],'rb').read()==before
    assert store.session_user(legacy)=='runtime-primary'
    dashboard.data.fetch_policies=lambda:[]
    dashboard.hubble_flows.fetch_summary=lambda **kw:FlowSummary(total=0,shown=0,scope='app')
    sock=socket.socket();sock.bind(('127.0.0.1',0));sock.listen(128)
    base='http://127.0.0.1:'+str(sock.getsockname()[1])
    server=uvicorn.Server(uvicorn.Config(dashboard.app,log_level='error'));thread=Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True);thread.start()
    deadline=time.monotonic()+10
    while not server.started and time.monotonic()<deadline:time.sleep(.02)
    assert server.started
    def client():return build_opener(ProxyHandler({}),HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(browser,path,body=None,form=False):
        headers={};payload=None
        if body is not None:
            payload=(urlencode(body) if form else json.dumps(body)).encode();headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
        try:
            with browser.open(Request(base+path,data=payload,headers=headers),timeout=5) as response:return response.status,response.read()
        except HTTPError as error:
            try:return error.code,error.read()
            finally:error.close()
    try:
        primary=client()
        assert call(primary,'/login',{'username':'runtime-primary','password':'runtime-fixture-password'},True)[0]==200
        assert call(primary,'/api/auth/ui/session')[0]==200
        assert call(primary,'/api/auth/users',{'username':'runtime-reader','password':'reader-fixture-password','pages':['policies']})[0]==200
        request=Request(base+'/api/auth/users/runtime-reader',data=json.dumps({'pages':['policies']}).encode(),headers={'Content-Type':'application/json'},method='PATCH')
        with primary.open(request,timeout=5) as response:assert response.status==200
        reader=client()
        assert call(reader,'/login',{'username':'runtime-reader','password':'reader-fixture-password'},True)[0]==200
        assert call(reader,'/api/policies')[0]==200
        assert call(reader,'/api/flows')[0]==403
        assert call(reader,'/api/auth/users')[0]==403
        body={'current_password':'reader-fixture-password','new_password':'changed-fixture-password','confirm_password':'changed-fixture-password'}
        assert call(reader,'/api/auth/ui/password',body)[0]==200
        assert call(reader,'/api/auth/ui/session')[0]==401
        assert call(primary,'/api/auth/ui/session')[0]==200
        assert store.verify('runtime-primary','runtime-fixture-password')
        print('OK samsung baseline runtime / original cookie / JSON models / user grants / password / session isolation')
    finally:
        server.should_exit=True;thread.join(timeout=10);assert not thread.is_alive();sock.close()
