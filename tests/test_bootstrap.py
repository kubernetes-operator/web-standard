import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch,MagicMock
from urllib.error import HTTPError,URLError
import json
spec=importlib.util.spec_from_file_location('bootstrap',Path(__file__).resolve().parents[1]/'src/access/bootstrap.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)

class BootstrapTests(unittest.TestCase):
    def test_rechecks_actual_role_after_login(self):
        with patch.object(b,'_call',side_effect=[{'token':'fixture-token','user':{'role':'viewer'}},{'username':'verified-admin','role':'admin'}]) as call:
            self.assertEqual(b.verify_admin('fixture-user','fixture-password'),'verified-admin')
            self.assertEqual(call.call_args_list[1].args,('/me',))
            self.assertEqual(call.call_args_list[1].kwargs,{'token':'fixture-token'})
    def test_login_admin_claim_cannot_override_current_viewer(self):
        with patch.object(b,'_call',side_effect=[{'token':'fixture-token','user':{'role':'admin'}},{'username':'fixture-user','role':'viewer'}]):
            with self.assertRaises(b.BootstrapDenied):b.verify_admin('fixture-user','fixture-password')
    def test_missing_token_and_identity_rejected(self):
        for responses,error in [([{}],b.BootstrapUnavailable),([{'token':'fixture-token'},{'role':'admin'}],b.BootstrapDenied)]:
            with self.subTest(responses=responses),patch.object(b,'_call',side_effect=responses):
                with self.assertRaises(error):b.verify_admin('fixture-user','fixture-password')
    def test_invalid_input_never_contacts_server(self):
        for username,password in [('', 'fixture-password'),('fixture-user',''),(None,'fixture-password'),('fixture-user','x'*4097)]:
            with patch.object(b,'_call') as call:
                with self.assertRaises(b.BootstrapDenied):b.verify_admin(username,password)
                call.assert_not_called()
    def test_transport_uses_fixed_host_timeout_and_no_redirect(self):
        opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=b'{"ok":true}'
        with patch.object(b,'build_opener',return_value=opener):
            self.assertEqual(b._call('/me',token='fixture-token'),{'ok':True})
        request=opener.open.call_args.args[0]
        self.assertEqual(request.full_url,b.BASE+'/me');self.assertEqual(opener.open.call_args.kwargs,{'timeout':5})
        self.assertEqual(request.get_header('Authorization'),'Bearer fixture-token')
        self.assertIsNone(b._NoRedirect().redirect_request(None,None,302,'',{},'http://untrusted'))
    def test_failure_does_not_echo_credentials_or_internal_error(self):
        for error,expected in [(HTTPError(b.BASE,401,'fixture-password',{},None),b.BootstrapDenied),(HTTPError(b.BASE,302,'fixture-password',{},None),b.BootstrapUnavailable),(URLError('fixture-password'),b.BootstrapUnavailable)]:
            opener=MagicMock();opener.open.side_effect=error
            with patch.object(b,'build_opener',return_value=opener):
                with self.assertRaises(expected) as raised:b._call('/login',{'password':'fixture-password'})
                self.assertNotIn('fixture-password',str(raised.exception))
    def test_malformed_or_oversized_response_fails_closed(self):
        for data in (b'[]',b'invalid',b'x'*(b.MAX_RESPONSE+1)):
            opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=data
            with patch.object(b,'build_opener',return_value=opener):
                with self.assertRaises(b.BootstrapUnavailable):b._call('/me',token='fixture-token')
    def test_header_injection_token_rejected(self):
        with patch.object(b,'build_opener') as opener:
            with self.assertRaises(b.BootstrapUnavailable):b._call('/me',token='fixture\r\nInjected: value')
            opener.assert_not_called()
