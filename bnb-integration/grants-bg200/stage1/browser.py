from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':375,'height':800})
 page.goto(Path('BNB_Review.html').resolve().as_uri())
 for _ in range(2):
  for net in ['56','204']:
   page.select_option('#chain',net)
   for i,k in enumerate(['candidate','ambiguous','candidate · duplicate','removed · removed','unmatched','unmatched','multiple · multiple','pending','conflict · conflict']):
    page.select_option('#scenario',index=i)
    assert page.inner_text('#data')==k
    assert page.evaluate('document.documentElement.scrollWidth<=375')
  page.click('#lang')
 page.select_option('#scenario',index=0)
 for v,x in [('99','under'),('101','over'),('0','invalid')]:
  page.fill('#amount',v);assert page.inner_text('#data')==x
 print('39 checks passed')
 b.close()
