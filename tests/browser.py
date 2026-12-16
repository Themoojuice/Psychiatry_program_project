"""Exercise both the delivered snapshot and fresh build in real Chrome."""
from pathlib import Path
import re, json, subprocess, tempfile, shutil
chrome=shutil.which("google-chrome") or shutil.which("chromium")
if not chrome: raise RuntimeError("Headless Chrome is required for this optional browser test")
root=Path(__file__).resolve().parents[1]
probe=r"""<script>
try {
function check(c,s){if(!c)throw Error(s)}
function count(id){return $(id).querySelectorAll('tbody tr').length}
check(document.querySelectorAll('#cards article').length===6,'six opportunities');
check(count('results')===65,'date filter');
$('source').value='b';jobs();check(count('results')===77,'second source');
$('keyword').value='232221';jobs();check(count('results')===1,'text filter');
$('reset').click();check(count('results')===114,'all dates');
$('source').value='d';jobs();check(count('results')===23,'Medlo');
$('source').value='a';jobs();check(count('results')===23,'other ads');
check($('answer').textContent.includes('44,960'),'gross');
$('super0').value='in';$('super1').value='add';$('prior').value=100000;$('weekly').value=700;calc();
check($('cash').textContent.includes('44,000') && $('cash').textContent.includes('14,710') && $('cash').textContent.includes('23,490'),'combined PAYG estimate');
$('to1').value='2027-07-01';calc();check($('cash').textContent.includes('1 July'),'financial year split');
fill(1);check(!$('super1').value,'clear old terms');
$('pick0').value=5;fill(0);$('pick1').value=6;fill(1);
check($('answer').textContent.includes('11 days'),'overlap');
$('pick0').value=1;fill(0);check($('answer').textContent.includes('1 full day'),'gap');
$('shift1').value=99;calc();check($('answer').textContent.includes('No combined'),'bad shift number');
check(count('fieldtable')===55,'points');
check($('field').textContent.includes('7 of 11'),'baseline');
check(csvNames('id,scientific_name,notes\r\n4,"Maratus volans","test, ""more""\nmore"\r\n')[0]==='Maratus volans','quoted csv');
$('own').value='Maratus volans';$('use').click();
check($('field').textContent.includes('10 of 11'),'life list');
$('clear').click();check($('field').textContent.includes('7 of 11'),'forget');
$('place').value='austin';$('kind').value='Agaricomycetes';field();check($('field').textContent.includes('121 of 133'),'fungi');
$('zone').value='VIC';directory();check(count('directory')===21,'VIC directory');
document.querySelector('#cards [data-site]').click();check(val('place')==='darwin','linked site');
for(let button of nav){button.click();check(!$(button.dataset.view).hidden,'nav');check(document.documentElement.scrollWidth<=window.innerWidth+2,button.dataset.view+' overflows by '+(document.documentElement.scrollWidth-window.innerWidth))}
document.body.setAttribute('data-check','ok')
} catch(e){document.body.setAttribute('data-failure',e.message)}
</script>"""
previous=None
for folder,width in [('outputs',1366),('local',390)]:
    src=(root/folder/"START_HERE.html").read_text(encoding="utf-8")
    data=json.loads(src.split('id="data">')[1].split('</script>')[0])
    if previous is not None: assert data==previous, "Atlas data differ"
    previous=data
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"check.html"
        p.write_text(src.replace("</body>",probe+"</body>"),encoding="utf-8")
        x=subprocess.run([chrome,"--headless","--disable-gpu","--no-first-run","--disable-background-networking","--user-data-dir="+str(Path(d)/"profile"),f"--window-size={width},900","--dump-dom",p.as_uri()],capture_output=True,text=True,timeout=45)
        if '<body data-check="ok">' not in x.stdout:
            print(re.findall("<body[^>]*>",x.stdout)[:1],x.stderr[-400:])
            raise RuntimeError("Browser did not complete validation")
        print(folder,width,"passed in Chrome")
