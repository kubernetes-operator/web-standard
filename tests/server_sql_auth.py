"""운영 모듈을 import하지 않고 임시 SQLite에서 웹 계정 계약을 검증한다."""
import concurrent.futures
import json
import os
import uuid
from pathlib import Path
import sys
from threading import Barrier
from unittest.mock import Mock
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text, select, update
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/access'))
import sql_auth as auth
import bootstrap

PAYLOAD={'username':'local-admin','password':'local-test-password','confirm_password':'local-test-password','canggu_username':'canggu-test-admin','canggu_password':'canggu-test-password'}

@pytest.fixture
def platform(tmp_path,monkeypatch):
    monkeypatch.setattr(auth,'ITERATIONS',1000)
    dsn=os.environ.get('WS_TEST_POSTGRES_DSN');admin=None;schema=None
    if dsn:
        if dsn!='postgresql://ws_test:ws_test_fixture@ws-platform-postgres:5432/ws_test':raise RuntimeError('Only the dedicated disposable PostgreSQL is permitted')
        admin=create_engine(dsn);schema='ws_test_'+uuid.uuid4().hex
        with admin.begin() as conn:conn.execute(text('CREATE SCHEMA '+schema))
        engine=create_engine(dsn,connect_args={'options':'-csearch_path='+schema})
    else:engine=create_engine('sqlite:///'+str(tmp_path/'accounts.db'),connect_args={'check_same_thread':False})
    with engine.begin() as c:
        c.execute(text('CREATE TABLE existing_business(id INTEGER PRIMARY KEY,value TEXT)'))
        c.execute(text("INSERT INTO existing_business VALUES(1,'preserved')"))
    verifier=Mock(return_value='verified-canggu-admin')
    app=FastAPI();store=auth.install(app,engine,verifier=verifier)
    @app.get('/')
    def index():return {'business':'preserved'}
    @app.get('/presets')
    def presets():return {'presets':[]}
    @app.post('/products')
    def create_product():return {'created':True}
    @app.get('/debug')
    def debug():return {'diagnostic':'fixture'}
    with TestClient(app,base_url='https://testserver') as client:
        yield engine,store,verifier,client
    engine.dispose()
    if admin:
        with admin.begin() as conn:conn.execute(text('DROP SCHEMA '+schema+' CASCADE'))
        admin.dispose()

def finish_first_login(client,name,initial,new):
    login=client.post('/api/auth/login',json={'username':name,'password':initial})
    assert login.json()['mustChangePassword'] and login.json()['next']=='/login'
    assert client.get('/api/auth/users').status_code==403
    assert client.post('/api/auth/ui/password',json={'current_password':initial,'new_password':new,'confirm_password':new}).status_code==200

def setup(platform):
    engine,store,verifier,client=platform
    temporary='initial-fixture-admin'
    assert client.post('/api/auth/bootstrap',json={**PAYLOAD,'password':temporary,'confirm_password':temporary}).status_code==200
    finish_first_login(client,PAYLOAD['username'],temporary,PAYLOAD['password'])
    response=client.post('/api/auth/login',json={k:PAYLOAD[k] for k in ('username','password')})
    assert response.status_code==200,response.text
    return engine,store,verifier,client

def test_registration_requires_canggu_and_is_once_only(platform):
    engine,store,verifier,client=platform
    verifier.side_effect=bootstrap.BootstrapDenied('fixture')
    assert client.post('/api/auth/bootstrap',json=PAYLOAD).status_code==403
    assert client.get('/api/auth/status').json()=={'bootstrapRequired':True}
    verifier.side_effect=bootstrap.BootstrapUnavailable('fixture')
    assert client.post('/api/auth/bootstrap',json=PAYLOAD).status_code==503
    verifier.side_effect=None
    assert client.post('/api/auth/bootstrap',json=PAYLOAD).status_code==200
    assert client.get('/api/auth/status').json()=={'bootstrapRequired':False}
    assert client.post('/api/auth/bootstrap',json={**PAYLOAD,'username':'another-admin'}).status_code==409
    assert verifier.call_args.args==('canggu-test-admin','canggu-test-password')
    with engine.connect() as c:
        assert c.execute(text('SELECT value FROM existing_business')).scalar_one()=='preserved'
        persisted=str(c.execute(select(auth.users)).mappings().all())
        assert 'canggu-test' not in persisted
        assert PAYLOAD['password'] not in persisted
    store.initialize()
    assert not store.requires_bootstrap()

def test_bootstrap_password_confirmation_fails_before_external_request(platform):
    _,store,verifier,client=platform
    assert client.post('/api/auth/bootstrap',json={**PAYLOAD,'confirm_password':'different'}).status_code==400
    verifier.assert_not_called()
    assert store.requires_bootstrap()

def test_cookie_protected_routes_and_logout(platform):
    _,_,_,client=platform
    assert client.get('/',headers={'Accept':'text/html'},follow_redirects=False).status_code==303
    assert client.get('/api/auth/ui/session').status_code==401
    setup(platform)
    session=client.get('/api/auth/ui/session').json()
    assert session['role']=='admin' and session['canManageUsers']
    cookie=str(client.cookies)
    assert 'ws_tashkent_session' in cookie
    assert client.get('/').status_code==200
    assert client.post('/api/auth/logout').status_code==200
    assert client.get('/').status_code==401

def test_viewer_grants_enforced_on_data_and_user_endpoints(platform):
    _,_,_,client=setup(platform)
    response=client.post('/api/auth/users',json={'username':'viewer','password':'initial-viewer','pages':['presets']})
    assert response.status_code==200,response.text
    client.post('/api/auth/logout')
    finish_first_login(client,'viewer','initial-viewer','viewer-test-password')
    response=client.post('/api/auth/login',json={'username':'viewer','password':'viewer-test-password'})
    assert response.status_code==200,response.text
    assert client.get('/presets').status_code==200
    assert client.get('/').status_code==403
    assert client.get('/debug').status_code==403
    assert client.post('/products').status_code==403
    assert client.get('/api/auth/users').status_code==403
    assert client.post('/api/auth/users',json={'username':'forged','password':'forged-test-password','role':'admin'}).status_code==403
    assert client.get('/api/auth/ui/session').json()['pages']==['presets','settings']

def test_edits_apply_to_existing_session_immediately(platform):
    _,store,_,client=setup(platform)
    client.post('/api/auth/users',json={'username':'viewer','password':'initial-viewer','pages':['presets']})
    token=store.login('viewer','initial-viewer')
    before=store.principal(token)
    assert before['pages']==['presets']
    assert client.patch('/api/auth/users/viewer',json={'pages':[]}).status_code==200
    assert store.principal(token)['pages']==[]
    assert client.patch('/api/auth/users/local-admin',json={'role':'viewer','pages':[]}).status_code==409
    assert client.patch('/api/auth/users/viewer',json={'pages':['users']}).status_code==400

def test_password_current_confirmation_invalidates_all_sessions(platform):
    _,store,_,client=setup(platform)
    old=store.login('local-admin',PAYLOAD['password'])
    body={'current_password':PAYLOAD['password'],'new_password':'changed-test-password','confirm_password':'different-password'}
    assert client.post('/api/auth/ui/password',json=body).status_code==400
    body['confirm_password']=body['new_password'];body['current_password']='incorrect'
    assert client.post('/api/auth/ui/password',json=body).status_code==403
    body['current_password']=PAYLOAD['password']
    response=client.post('/api/auth/ui/password',json=body)
    assert response.status_code==200,response.text
    assert response.json()['reauthenticate']
    assert client.get('/api/auth/ui/session').status_code==401
    with pytest.raises(HTTPException):store.principal(old)
    assert client.post('/api/auth/login',json={'username':'local-admin','password':PAYLOAD['password']}).status_code==401
    assert client.post('/api/auth/login',json={'username':'local-admin','password':body['new_password']}).status_code==200

def test_foreign_origin_mutation_rejected(platform):
    _,_,_,client=setup(platform)
    assert client.post('/api/auth/logout',headers={'Origin':'https://untrusted.example'}).status_code==403
    assert client.get('/api/auth/ui/session').status_code==200
    assert client.post('/api/auth/logout',headers={'Origin':'https://testserver'}).status_code==200

def test_expired_or_missing_user_session_denied(platform):
    engine,store,_,_=setup(platform)
    token=store.login('local-admin',PAYLOAD['password'])
    with engine.begin() as c:c.execute(update(auth.sessions).values(expires=0))
    with pytest.raises(HTTPException):store.principal(token)

def test_concurrent_bootstrap_only_creates_one_admin(platform):
    engine,store,verifier,_=platform
    barrier=Barrier(2)
    verifier.side_effect=lambda *args:barrier.wait(timeout=5)
    def register(name):
        try:return store.register(auth.BootstrapBody(**{**PAYLOAD,'username':name}))
        except HTTPException as error:return error.status_code
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(register,['admin-one','admin-two']))
    assert len([r for r in results if r==409])==1
    assert len(store.list_users())==1

def test_rate_limit_without_external_contact(platform):
    _,_,verifier,client=platform
    for _ in range(10):assert client.post('/api/auth/login',json={'username':'none','password':'test-password'}).status_code==401
    assert client.post('/api/auth/login',json={'username':'none','password':'test-password'}).status_code==429
    verifier.assert_not_called()


def test_common_login_page_exists_and_cookie_flags(platform):
    _,_,_,client=platform
    response=client.get('/login')
    assert response.status_code==200
    assert '__PROJECT__' not in response.text and 'ws-project-tashkent' in response.text
    assert '새 비밀번호 확인' in response.text and 'canggu 관리자 확인' in response.text
    client.post('/api/auth/bootstrap',json=PAYLOAD)
    login=client.post('/api/auth/login',json={'username':'local-admin','password':PAYLOAD['password']})
    assert all(flag in login.headers['set-cookie'] for flag in ('HttpOnly','Secure','SameSite=strict'))
    assert login.json()['next']=='/login' and login.json()['mustChangePassword']

def test_viewer_login_lands_on_first_granted_page(platform):
    _,_,_,client=setup(platform)
    client.post('/api/auth/users',json={'username':'viewer','password':'initial-viewer','pages':['presets']})
    finish_first_login(client,'viewer','initial-viewer','viewer-test-password')
    response=client.post('/api/auth/login',json={'username':'viewer','password':'viewer-test-password'})
    assert response.json()['next']=='/presets'
    client.post('/api/auth/logout')
    # Settings-only accounts never land on a forbidden business page.
    client.post('/api/auth/login',json={'username':'local-admin','password':PAYLOAD['password']})
    client.patch('/api/auth/users/viewer',json={'pages':[]})
    response=client.post('/api/auth/login',json={'username':'viewer','password':'viewer-test-password'})
    assert response.json()['next']=='/settings'


def test_password_change_during_login_cannot_create_valid_old_password_session(platform,monkeypatch):
    _,store,_,client=setup(platform)
    original=auth.digest;changed=False
    def race(password,salt):
        nonlocal changed
        value=original(password,salt)
        if password==PAYLOAD['password'] and not changed:
            changed=True
            store.edit('local-admin',{'password':'raced-fixture-password'})
        return value
    monkeypatch.setattr(auth,'digest',race)
    response=client.post('/api/auth/login',json={'username':'local-admin','password':PAYLOAD['password']})
    assert changed
    if response.status_code==200:assert client.get('/api/auth/ui/session').status_code==401
    else:assert response.status_code==401


def test_pending_gate_persists_and_only_change_unlocks(platform):
    engine,store,_,client=platform
    client.post('/api/auth/bootstrap',json=PAYLOAD)
    credentials={k:PAYLOAD[k] for k in ('username','password')}
    client.post('/api/auth/login',json=credentials)
    assert client.get('/api/auth/status').json()['mustChangePassword']
    assert 'pages' not in client.get('/api/auth/ui/session').json()
    assert client.get('/',headers={'Accept':'text/html'},follow_redirects=False).headers['location']=='/login'
    assert client.get('/api/auth/users').json()['code']=='PASSWORD_CHANGE_REQUIRED'
    assert client.post('/products').status_code==403
    assert client.post('/api/auth/logout').status_code==200
    store.initialize()
    client.post('/api/auth/login',json=credentials)
    old=store.login(**credentials)
    change=dict.fromkeys(['current_password','new_password','confirm_password'],credentials['password'])
    assert client.post('/api/auth/ui/password',json=change).status_code==400
    assert client.get('/').status_code==403
    change.update(new_password='new-password-fixture',confirm_password='new-password-fixture')
    assert client.post('/api/auth/ui/password',json=change).status_code==200
    with pytest.raises(HTTPException):store.principal(old)
    assert client.get('/').status_code==401
    assert client.post('/api/auth/login',json=credentials).status_code==401
    assert client.post('/api/auth/login',json={**credentials,'password':change['new_password']}).status_code==200
    assert client.get('/').status_code==200

def test_existing_database_keeps_credentials(platform):
    engine,store,_,client=platform
    with engine.begin() as conn:
        auth.pending.drop(conn)
        salt='ab'*16
        digest=auth.digest('legacy-fixture',salt)
        conn.execute(auth.users.insert().values(username='legacy',salt=salt,password_hash=digest,role='admin',pages='[]'))
    store.initialize()
    assert client.post('/api/auth/login',json={'username':'legacy','password':'legacy-fixture'}).json()['next']=='/'
    assert client.get('/').status_code==200
    with engine.connect() as conn:
        assert conn.execute(select(auth.users.c.password_hash)).scalar_one()==digest
