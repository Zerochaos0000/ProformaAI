import os
import sys
from playwright.sync_api import sync_playwright
CDN={'chart.min.js':('application/javascript','/tmp/cdn/node_modules/chart.js/dist/chart.min.js'),
     'xlsx.full.min.js':('application/javascript','/tmp/cdn/node_modules/xlsx/dist/xlsx.full.min.js')}
def cdn(page):
    for k,(ct,p) in CDN.items():
        page.route('**/'+k,lambda r,_q=None,ct=ct,pth=p:r.fulfill(status=200,content_type=ct,body=open(pth,'rb').read()))
    page.route('**/*googletagmanager*',lambda r:r.abort())
    page.route('https://fonts.*/**',lambda r:r.abort())
W='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))+'/'
