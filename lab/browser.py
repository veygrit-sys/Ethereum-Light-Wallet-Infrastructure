from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import os,shutil
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM',shutil.which('chromium')))
 for width in [390,1280]:
  p=b.new_page(viewport={'width':width,'height':900})
  errors=[];net=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
  p.goto(Path(__file__).with_name('index.html').as_uri())
  expect(p.locator('#status')).to_have_text('Outputs match')
  assert not errors,errors
  for i in range(7):
   p.locator('nav button').nth(i).click()
   if i==4:
    p.click('#measure')
    expect(p.locator('#bench')).to_contain_text('Variable',timeout=15000)
    p.select_option('#session','0')
    assert p.locator('#latest tr').count()==13
    for option in ['1','2','3','4','5']:
     p.select_option('#session',option)
     assert p.locator('#latest tr').count()==(13 if option=='1' else 7)
   if i==5:
    p.click('#verify')
    expect(p.locator('#restored')).to_contain_text('Verified blocks',timeout=20000)
    assert '142' in p.inner_text('#restored') and '5 / 5' in p.inner_text('#restored')
    print(p.inner_text('#restored').replace('\n',' '),flush=True)
   if i==6:
    p.fill('#budget','0')
    expect(p.locator('#privateResult')).to_contain_text('100.000%')
    p.fill('#budget','1')
    expect(p.locator('#privateResult')).to_contain_text('55.000%')
    p.fill('#slots','257')
    expect(p.locator('#privateResult')).to_contain_text('Require')
   assert p.evaluate('document.body.scrollWidth<=innerWidth'),(width,i)
  assert not net and not errors,(net,errors)
  print(width,'all tabs passed, zero external requests')
  p.close()
 b.close()
