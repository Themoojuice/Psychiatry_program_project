// DOM smoke check for the self-contained dashboard. Only built-in modules.
const fs=require('node:fs');
const smoke=html=>{const script=html.split('<script>')[1].split('</script>')[0],nodes={};
let root={querySelector:s=>nodes[s.slice(1)],addEventListener:(t,h)=>root.input=h};
function buffer(h){for(let m of h.matchAll(/<(?:select|input|div|output|span|tbody|small|p) [^<>]*?id="([^"]+)"[^>]*>/g)){const id=m[1];nodes[id]={id,value:m[0].match(/value="([^"]*)"/)?.[1]??(id==='fy'?'2026':id==='basis'?'mixed':''),validity:{valid:true},set innerHTML(v){this.html=v;buffer(v)},get innerHTML(){return this.html}}}}
buffer(html.split('<script>')[0]);new Function('document',script)({getElementById:()=>root});
function set(id,val){nodes[id].value=String(val);root.input({target:nodes[id]})}
function verify(flag,msg){if(!flag)throw Error(msg)}
verify(nodes.backups.html.includes('Traralgon West')&&nodes.backups.html.includes('$114.80/h'),'alternative cash');
verify(nodes.paybars.html.includes('$105.00/h'),'gross');set('prior',45000);verify(nodes.paybars.html.includes('$71.40/h'),'tax calculation');
verify(nodes.status.textContent.match(/Hold/g).length===10,'open gates');
set('hours',12);verify(nodes.paybars.html.includes('$51.00/h'),'12 hours');
set('site',2);verify(nodes.detail.html.includes('Lundin'),'switch site'); set('siteQuote',165);verify(nodes.paybars.html.includes('$165.00/hour'),'manual quote');
for(let j=0;j<5;j++){set('gate'+j,'pass');set('score'+j,80)}
verify(!nodes.status.textContent.includes('80.00'),'car-free gate required');
set('gate5','pass');verify(nodes.status.textContent.includes('80.00'),'threshold');set('score0',30);verify(nodes.status.textContent.includes('50.00'),'penalty');set('gate1','fail');verify(nodes.status.textContent.includes('Excluded'),'gate');
set('basis','abn');set('fy',2027);set('prior','');set('site',0);verify(nodes.detail.html.includes('Maryborough'),'switch back');
set('site',6);verify(nodes.detail.html.includes('Casuarina'),'Darwin evidence');
set('site',9);verify(nodes.detail.html.includes('Fremantle'),'Fremantle evidence');
return 'Passed. Pay, time, taxes, gates, penalty, threshold, site change, rate entry and rendering.'};
for (let file of process.argv.slice(2)) console.log(file,smoke(fs.readFileSync(file,'utf8')));
