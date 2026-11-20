"""역할/페이지 정책은 프로젝트 프레임워크와 무관하게 같은 계약을 따른다."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/access'))
sys.path.insert(0,str(ROOT/'scripts'))
import page_policy
from scope import PROJECTS

class AccessTests(unittest.TestCase):
    def test_catalog_matches_seven_applications(self):
        self.assertEqual(set(page_policy.PAGES),set(PROJECTS))
        self.assertNotIn('pangyo',page_policy.PAGES)
    def test_explicit_grants_are_not_replaced_with_legacy_full_access(self):
        for project in PROJECTS:
            self.assertEqual(page_policy.effective(project,'viewer',[]),['settings'])
    def test_user_management_is_always_administrator_only(self):
        for project in PROJECTS:
            self.assertFalse(page_policy.allowed(project,'viewer',None,'users'))
            with self.assertRaises(ValueError):page_policy.normalize(project,'viewer',['users'])
    def test_unknown_pages_and_roles_fail_closed(self):
        for role in ['admin','viewer','other']:
            self.assertFalse(page_policy.allowed('canggu',role,None,'unknown'))
        with self.assertRaises(ValueError):page_policy.normalize('pangyo','admin',[])
    def test_legacy_and_explicit_permissions_are_distinct(self):
        self.assertTrue(page_policy.allowed('bali','viewer',None,'notes'))
        self.assertFalse(page_policy.allowed('bali','viewer',[],'notes'))
    def test_usernames_are_route_safe(self):
        self.assertEqual(page_policy.normalize_username(' tester '),'tester')
        self.assertEqual(page_policy.normalize_username('사용자-1'),'사용자-1')
        for value in ['', 'a/b', 'a'+chr(92)+'b', 'a%2Fb', 'a b', 'a'+chr(0)+'b']:
            with self.assertRaises(ValueError):page_policy.normalize_username(value)
