"""Offline assertions for the self-contained HTML. Requires Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import shutil,os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get("CHROMIUM",shutil.which("chromium")))
 for width in [390,1280]:
  p=b.new_page(viewport=dict(width=width,height=900))
  err=[];requests=[]
  p.on("pageerror",lambda x:err.append(str(x)))
  p.on("request",lambda r:requests.append(r.url) if r.url.startswith('http') else None)
  p.goto(Path(__file__).with_name("index.html").as_uri())
  def ready():
   expect(p.locator("#status")).to_have_text("Outputs match")
  ready()
  assert p.evaluate("document.body.scrollWidth<=innerWidth")
  assert not p.locator('#file').is_visible()
  from itertools import product
  cells=0
  for chain,kind,ids,fault in product(['56','204'],['unit','varied'],['decimal','opaque'],['all','late','duplicate','half','wrong']):
   for k,v in [('chain',chain),('kind',kind),('ids',ids),('fault',fault)]:
    p.select_option('#'+k,v)
   p.click('#run');ready()
   assert p.evaluate("last.held")=={'all':0,'half':5000}.get(fault,1)
   cells+=1
  assert cells==40
  p.select_option('#fault','all')
  p.select_option('#count','100000')
  p.click('#run'); ready()
  assert p.evaluate('last.accepted')==100000
  p.select_option('#kind','custom')
  for content in [b'[1,2,97]',b'[0,1]',b'[1]',b'{}',b'[1.1,3]',b'[1,98]',b'[true,5]',b'[2,',b'[-1,1]',b'[]']:
   p.set_input_files('#file',dict(name='batch.json',mimeType='application/json',buffer=content))
   p.click('#run')
   if content==b'[1,2,97]':
    ready()
    for btn in ['save','csv']:
     with p.expect_download() as dl:p.click('#'+btn)
     assert dl.value.path().stat().st_size>30
   else:expect(p.locator("#status")).to_have_text("Not verified")
  for i in [1,2,3]:
   p.locator('nav button').nth(i).click()
   assert p.evaluate("document.body.scrollWidth<=innerWidth")
   if i==1:assert p.locator('table tr').count()==12
   if i==2:
    assert '52 / 64' in p.inner_text('#proof') and '2 / 64' in p.inner_text('#proof')
    p.select_option('#block','B')
    p.locator('#retry').press('End')
    assert p.inner_text('#proof').count('0 / 64')==2
  assert not err and not requests,(err,requests)
  print(width,'PASS, 40 scenarios + 10 import cases, 100k, export and navigation, no network requests or page exceptions')
  p.close()
 b.close()
