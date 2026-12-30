// Run with Node 20+ and Python. Logic-only DOM stand-ins do not test CSS or browser layout.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import {execFileSync} from 'node:child_process';
const source=readFileSync(new URL('./index.html',import.meta.url),'utf8');
const elements={};
for(const [,id] of source.matchAll(/ id="([^"]+)"/g)){
  elements[id]={id,checked:true,clientWidth:700,classList:{toggle(){}},replaceChildren(...nodes){this.items=nodes}};
}
elements['model-data'].textContent=source.split('type="application/json">')[1].split('</script>')[0];
const buttons={};
for(const tag of ['page','key']){
  buttons['[data-'+tag+']']=[...source.matchAll(new RegExp('data-'+tag+'="([^"]+)"','g'))]
    .map(([,value])=>({dataset:{[tag]:value},setAttribute(k,v){this[k]=v;}}));
}
buttons['.panel']=['explore','compare','method'].map(id=>elements[id]);
const ctx={document:{getElementById:id=>elements[id],querySelectorAll:q=>buttons[q]},
  Option:class{},window:{addEventListener(){}}};
const run=script=>runInNewContext(script,ctx);
run(source.split('<script>')[1].split('</script>')[0]);
const ref=JSON.parse(execFileSync(process.env.PYTHON||'python',['-c',
  'from local_api import *;print(json.dumps({k:[predict(k,n+1) for n in range(250)] for k in DATA}))'
],{encoding:'utf8'}));
let count=0;
for (const button of buttons['[data-key]']){
  button.onclick();
  const key=button.dataset.key;
  const results=run('data[key].examples.map(r=>score(data[key],r))');
  results.forEach((item,i)=>{
    const values=[item.probability,...item.predictions], expected=ref[key][i];
    [expected.probability,...Object.values(expected.predictions)].forEach((x,j)=>{
      assert.ok(Math.abs(x-values[j]) < 1e-9);
      count++;
    });
  });
  elements.prev.onclick();assert.equal(run('index'),249);
  elements.next.onclick();assert.equal(run('index'),0);
  elements.random.onclick();assert.notEqual(run('index'),0);
  elements.chart.onclick({target:{dataset:{point:'63'}}});assert.equal(run('index'),63);
  for(const w of [275,700]) for(let j=0;j<8;j++){
    elements.chart.clientWidth=w;
    elements.field.onchange({target:{value:j}});
    for(const flag of [true,false]){
      elements.fit.checked=flag;
      elements.fit.onchange();
      assert.equal(elements.chart.innerHTML.match(/data-point=/g).length,250);
      assert.ok(!/NaN|undefined|Infinity/.test(elements.chart.innerHTML+elements.stats.innerHTML));
    }
  }
  for(const page of buttons['[data-page]']){
    page.onclick();
    assert.equal(elements[page.dataset.page].hidden,false);
  }
  assert.match(elements.compare.innerHTML,/Case 64/);
  buttons['[data-page]'][0].onclick();
}
assert.equal(count,3000);
console.log('Verified 3,000 predictions against Python, 3 scenarios, 24 feature selections, controls and navigation.');
