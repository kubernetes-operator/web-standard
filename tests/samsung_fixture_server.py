"""삼성 대시보드 실제 소스 + 임시 계정 파일 + 고정 업무 데이터. 클러스터 접근 없음."""
from pathlib import Path
import os
import socket
import sys
import tempfile
import uvicorn
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'samsung/operator'))
with tempfile.TemporaryDirectory(prefix='ws-samsung-') as directory:
    os.environ['DASHBOARD_CREDENTIALS_PATH']=directory+'/fixture.json'
    os.environ['DASHBOARD_USERNAME']='browser-primary'
    os.environ['DASHBOARD_PASSWORD']='primary-fixture-password'
    os.environ['DASHBOARD_URL_PREFIX']='/traffic-dashboard'
    from k8s_traffic_operator.dashboard import app as dashboard
    from k8s_traffic_operator.dashboard.data import PolicySummary
    from k8s_traffic_operator.dashboard.hubble_flows import FlowSummary
    def prohibited(*args,**kwargs):raise RuntimeError('Cluster access forbidden in fixture')
    dashboard.data._custom_api=prohibited
    dashboard.data.fetch_policies=lambda:[PolicySummary(namespace='fixture',name='fixture-policy')]
    dashboard.hubble_flows.fetch_summary=lambda **kwargs:FlowSummary(total=0,shown=0,scope='app')
    dashboard.auth.reset_store_cache()
    class PrefixProxy:
        async def __call__(self,scope,receive,send):
            if scope['type']=='http' and (scope['path']=='/traffic-dashboard' or scope['path'].startswith('/traffic-dashboard/')):
                scope=dict(scope);scope['path']=scope['path'][len('/traffic-dashboard'):] or '/';scope['raw_path']=scope['path'].encode()
            await dashboard.app(scope,receive,send)
    sock=socket.socket();sock.bind(('127.0.0.1',0));sock.listen(128)
    print('URL http://127.0.0.1:'+str(sock.getsockname()[1]),flush=True)
    try:uvicorn.Server(uvicorn.Config(PrefixProxy(),log_level='warning')).run(sockets=[sock])
    finally:sock.close();dashboard.auth.reset_store_cache()
