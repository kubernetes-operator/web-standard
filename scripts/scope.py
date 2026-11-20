"""사용자가 승인한 대상. 모든 통합/릴리스 작업의 단일 범위 정의."""
PROJECTS = ('bali', 'canggu', 'gimpo', 'samsung', 'seongnam', 'seoul', 'tashkent')
EXCLUDED = frozenset({'pangyo'})
def assert_projects(names):
    names=set(names)
    if names-set(PROJECTS): raise ValueError('Out-of-scope application(s): '+', '.join(sorted(names-set(PROJECTS))))
    return names
