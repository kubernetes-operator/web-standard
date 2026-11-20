/* 공통 고정 프레임. 기존 React/Vue 소유 노드와 업무 이벤트를 재배치하지 않는다. */
(function(){
'use strict';
var root=document.documentElement;
var project=(root.className.match(/ws-project-([\w-]+)/)||[])[1];
var titles={bali:'메모',canggu:'클러스터 운영',gimpo:'백업·복구',samsung:'트래픽 운영',seongnam:'OS 모니터링',seoul:'클러스터 점검',tashkent:'모델 팩토리'};
if(project==='pangyo'||!titles[project])return;
var header,sidebar,nav,footer,account,scrim,toggle,items=[],actions=[],signature='',accountSignature='',queued=false,activePage='overview';
var mobile=window.matchMedia('(max-width:760px)');
function el(tag,cls,text){var n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;}
function text(n,value){if(n.textContent!==value)n.textContent=value;}
function hide(n){if(n&&!n.hasAttribute('data-ws-shell-original'))n.setAttribute('data-ws-shell-original','');}
function closeMenu(focus){document.body.classList.remove('ws-nav-open');toggle.setAttribute('aria-expanded','false');sidebar.inert=mobile.matches;if(focus)toggle.focus();}
function openMenu(){document.body.classList.add('ws-nav-open');toggle.setAttribute('aria-expanded','true');sidebar.inert=false;var first=nav.querySelector('button');if(first)first.focus();}
function setup(){
 header=el('header','ws-shell-header');header.setAttribute('aria-label','공통 상단 메뉴');
 toggle=el('button','ws-shell-menu-toggle','☰');toggle.type='button';toggle.setAttribute('aria-label','서비스 메뉴');toggle.setAttribute('aria-controls','ws-shell-sidebar');toggle.setAttribute('aria-expanded','false');toggle.addEventListener('click',function(){document.body.classList.contains('ws-nav-open')?closeMenu(true):openMenu();});
 var brand=el('a','ws-shell-brand');brand.href=location.pathname;brand.setAttribute('aria-label',titles[project]+' 홈');var mark=el('span','ws-ci');mark.setAttribute('aria-hidden','true');mark.innerHTML='<i></i><i></i><i></i><i></i>';brand.append(mark,el('span','ws-shell-title',titles[project]));
 var theme=el('select','ws-shell-theme');theme.setAttribute('aria-label','테마');theme.setAttribute('data-ws-theme-select','');[['system','시스템'],['light','Light'],['dark','Dark']].forEach(function(pair){var option=el('option','',pair[1]);option.value=pair[0];theme.append(option);});theme.value=root.getAttribute('data-ws-theme')||'system';account=el('div','ws-shell-header-end');header.append(toggle,brand,el('span','ws-shell-version','WEB STANDARD'),theme,account);
 sidebar=el('aside','ws-shell-sidebar');sidebar.id='ws-shell-sidebar';sidebar.setAttribute('aria-label','서비스 탐색');nav=el('nav','ws-shell-nav');nav.setAttribute('aria-label','주 메뉴');footer=el('div','ws-shell-nav-bottom');footer.append(el('p','','공통 디자인 · 개인 설정'));sidebar.append(el('p','ws-nav-caption','WORKSPACE'),nav,footer);
 scrim=el('button','ws-shell-scrim');scrim.type='button';scrim.setAttribute('aria-label','서비스 메뉴 닫기');scrim.tabIndex=-1;scrim.addEventListener('click',function(){closeMenu(true);});document.body.prepend(header,sidebar,scrim);sidebar.inert=mobile.matches;
 mobile.addEventListener('change',function(){closeMenu(false);});
}
function visible(n){return n&&n.isConnected&&!n.closest('[hidden]')&&n.getClientRects().length>0;}
function activate(node){if(node&&node.isConnected){node.click();closeMenu(false);}}
function collect(){var list=[];
 function add(label,node,key){if(!label||!node||node.hidden||node.closest('[hidden]'))return;list.push({label:label,key:key||label,run:function(){activate(node);}});}
 if(project==='seoul'||project==='seongnam'){
  document.querySelectorAll('#tabs button').forEach(function(n){add(n.textContent.trim(),n,n.dataset.hash||n.dataset.tab);});hide(document.querySelector('body > .topbar'));
 }else if(project==='gimpo'){
  document.querySelectorAll('.el-aside .el-menu-item').forEach(function(n){add(n.textContent.trim(),n,n.dataset.wsPage);});hide(document.querySelector('.el-aside'));hide(document.querySelector('.el-header'));
 }else if(project==='samsung'){
  var sdk=window.WSSettings;var grants=sdk&&sdk.supported?(sdk.pages||[]):null;document.querySelectorAll('body > .topbar .tabs > a').forEach(function(n){var href=n.getAttribute('href');var page=/\/policies(?:\?|$)/.test(href)?'policies':'flows';if(grants===null||grants.includes(page))add(n.textContent.trim(),n,href);});hide(document.querySelector('body > .topbar'));
 }else if(project==='tashkent'){
  var sdk=window.WSSettings;var grants=sdk&&sdk.supported?(sdk.pages||[]):null;document.querySelectorAll('body > header:not(.ws-shell-header) nav > a').forEach(function(n){var href=n.getAttribute('href');var page=href==='/products/new'?'new':href==='/presets'?'presets':href==='/debug'||href==='/dbcheck'?'debug':'products';if(grants===null||grants.includes(page))add(n.textContent.trim(),n,href);});hide(document.querySelector('body > header:not(.ws-shell-header)'));
 }else if(project==='canggu'){
  var sdk=window.WSSettings||{};var grants=Array.isArray(sdk.pages)?sdk.pages:null;
  var labels={overview:'개요',resources:'리소스',operations:'운영',activity:'활동',backup:'백업·복구',access:'접근 발급'};
  var categories=function(title){if(/웹 사용자/.test(title))return 'users';if(/백업|Velero/.test(title))return 'backup';if(/접근 발급|kubeconfig/.test(title))return 'access';if(/피드|이벤트|감사|이력/.test(title))return 'activity';if(/이슈|Operating|규칙/.test(title))return 'operations';return 'resources';};
  var allowed=function(page){return grants===null||grants.includes(page);};
  if(!allowed(activePage))activePage=Object.keys(labels).find(allowed)||'settings';
  Object.keys(labels).filter(allowed).forEach(function(page){list.push({label:labels[page],key:page,run:function(){activePage=page;schedule();window.scrollTo(0,0);closeMenu(false);}});});
  document.querySelectorAll('.app .panel').forEach(function(panel){var heading=panel.querySelector('h2');if(!heading)return;var page=categories(heading.textContent);var hidden=!allowed(page)||page!==activePage;if(panel.hidden!==hidden)panel.hidden=hidden;});
  var overview=document.querySelector('.app .overview');if(overview){var hidden=activePage!=='overview'||!allowed('overview');if(overview.hidden!==hidden)overview.hidden=hidden;}

  hide(document.querySelector('.app > header .ws-account-menu'));
 }else if(project==='bali'){
  var sdk=window.WSSettings;var granted=sdk&&sdk.supported?(sdk.pages||[]):['notes'];if(granted.includes('notes'))list.push({label:'메모',key:'notes',run:function(){window.scrollTo(0,0);closeMenu(false);}});hide(document.querySelector('#root header'));
 }
 return list;
}
function accountActions(){var list=Array.from(document.querySelectorAll('.ws-account-dropdown button')).filter(function(n){return !header.contains(n);}).map(function(n){return {label:n.textContent.trim(),run:function(){activate(n);}};});if(list.length&&window.WSSettings&&window.WSSettings.supported&&!list.some(function(a){return a.label==='비밀번호 변경';}))list.unshift({label:'비밀번호 변경',run:function(){window.WSSettings.open('personal');}});if(!list.length&&window.WSSettings&&window.WSSettings.supported&&(project==='tashkent'||project==='gimpo'))list=[{label:'비밀번호 변경',run:function(){window.WSSettings.open('personal');}},{label:'로그아웃',run:function(){window.WSSettings.logout();}}];return list;}
function refresh(){
 if(!header)setup();
 var signIn=Array.from(document.querySelectorAll('.ws-auth-card')).some(visible);
 var ready=!signIn&&(project==='gimpo'||project==='tashkent'||project==='samsung'||(project==='bali'&&!!document.querySelector('#root header'))||!!document.querySelector('.app > header,#tabs:not([hidden])'));
 if(document.body.classList.contains('ws-shell-ready')!==ready){document.body.classList.toggle('ws-shell-ready',ready);document.dispatchEvent(new CustomEvent('ws:shell-ready',{detail:{project:project,ready:ready}}));}
 if(!ready){closeMenu(false);return;}
 settingsNavigation();items=collect();var next=items.map(function(x){return x.key+'|'+x.label;}).join('\n');
 if(signature!==next){signature=next;var children=items.map(function(item,index){var b=el('button','',item.label);b.type='button';b.addEventListener('click',function(){if(items[index])items[index].run();});return b;});nav.replaceChildren.apply(nav,children);}
 Array.from(nav.children).forEach(function(b,index){var item=items[index];var current=item&&(item.key===location.hash||item.key===location.pathname||(project==='gimpo'&&item.key&&location.pathname.endsWith(item.key))||(project==='bali'&&index===0)||(project==='canggu'&&item&&item.key===activePage));if(current){if(b.getAttribute('aria-current')!=='page')b.setAttribute('aria-current','page');}else if(b.hasAttribute('aria-current'))b.removeAttribute('aria-current');});
 actions=accountActions();var key=actions.map(function(x){return x.label;}).join('|');
 if(key!==accountSignature){accountSignature=key;account.replaceChildren();if(actions.length){var d=el('details','ws-account-menu');var sum=el('summary','','계정');var panel=el('div','ws-account-dropdown');actions.forEach(function(a,index){var b=el('button',a.label==='로그아웃'?'ws-signout':'',a.label);b.type='button';b.addEventListener('click',function(){d.open=false;if(a.label==='비밀번호 변경'&&window.WSSettings&&window.WSSettings.supported)window.WSSettings.open('personal');else if(actions[index])actions[index].run();});panel.append(b);});d.append(sum,panel);account.append(d);}}
}
var footerKey='';function settingsNavigation(){var sdk=window.WSSettings;var key=sdk&&sdk.supported?'personal'+(sdk.canManageUsers?'|users':''):'';if(key===footerKey)return;footerKey=key;footer.replaceChildren(el('p','','공통 디자인 · 개인 설정'));if(key){var group=el('nav','ws-shell-nav');[['personal','개인 설정'],['users','사용자 관리']].forEach(function(pair){if(pair[0]==='users'&&!sdk.canManageUsers)return;var b=el('button','',pair[1]);b.type='button';b.addEventListener('click',function(){closeMenu(false);sdk.open(pair[0]);});group.append(b);});footer.prepend(group);}}
function schedule(){if(queued)return;queued=true;requestAnimationFrame(function(){queued=false;refresh();});}
function start(){refresh();new MutationObserver(schedule).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden']});document.addEventListener('ws:settings:ready',schedule);window.addEventListener('hashchange',schedule);window.addEventListener('popstate',schedule);document.addEventListener('keydown',function(e){if(e.key==='Escape'&&document.body.classList.contains('ws-nav-open'))closeMenu(true);if(e.key==='Tab'&&mobile.matches&&document.body.classList.contains('ws-nav-open')){var focus=Array.from(sidebar.querySelectorAll('button')).filter(visible);var first=focus[0],last=focus[focus.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}}});}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}());
