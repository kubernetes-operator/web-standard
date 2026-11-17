/* 운영 Bali 번들의 차이는 표시용 문자열에만 한정되는지 AST로 검증한다. */
const fs=require('node:fs');const path=require('node:path');const assert=require('node:assert/strict');
const parser=require('../../bali/demo-app/web/node_modules/@babel/parser');
const root=path.resolve(__dirname,'../.local/release/bali');
const oldDir=path.join(root,'original/static/js');const newDir=path.join(root,'payload/static/js');
const oldFile=fs.readdirSync(oldDir).find(f=>/^main\..*\.js$/.test(f));
const newFile=fs.readdirSync(newDir).find(f=>/^main\..*\.js$/.test(f));
const replacements=JSON.parse(fs.readFileSync(path.join(root,'bali-replacements.json'),'utf8'));
function normalize(node,isOld,parent) {
 if(node===null || typeof node!=='object') return node;
 if(Array.isArray(node)) return node.map(x=>normalize(x,isOld,parent));
 const out={};
 for(const key of Object.keys(node)) {
  if(['start','end','loc','extra','comments','leadingComments','trailingComments','innerComments','tokens'].includes(key))continue;
  let value=node[key];
  if(isOld && node.type==='StringLiteral' && key==='value') {
   if(Object.hasOwn(replacements,value))value=replacements[value];
   if(value==='#fff' && parent?.type==='ObjectProperty' && parent.key?.name==='color')value='var(--ws-on-accent)';
  }
  out[key]=normalize(value,isOld,node);
 }
 return out;
}
const original=parser.parse(fs.readFileSync(path.join(oldDir,oldFile),'utf8'),{sourceType:'unambiguous'});
const updated=parser.parse(fs.readFileSync(path.join(newDir,newFile),'utf8'),{sourceType:'unambiguous'});
assert.deepEqual(normalize(original,true),normalize(updated,false));
const js=fs.readFileSync(path.join(newDir,newFile),'utf8');
assert(js.includes('baseURL:"/demo-app"'));assert(js.includes('window.location.href="/demo-app"'));
console.log('OK: production Bali AST differs only in UI literals; API prefix and redirect preserved');
