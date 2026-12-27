"""Capture GLBs as loaded by Three.js. Run after npm install. Requires Playwright and Chromium."""
import sys,threading,shutil,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from pathlib import Path
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM',shutil.which('chromium')),args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    tab=b.new_page(viewport={'width':960,'height':720})
    tab.on('pageerror',lambda e:print(e,flush=True))
    tab.goto('http://127.0.0.1:%d/viewer.html?batch'%srv.server_port)
    tab.wait_for_function('!!window.show')
    for name in sys.argv[1:] or sorted(x.stem for x in Path('glb').glob('*.glb')):
        tab.evaluate('n=>window.show(n)',name)
        for angle,dir in [('angle',[.68,.45,-1 if name=='excavator' else 1]),('front',[1,.07,0]),('rear',[-1,.12,0])]:
            tab.evaluate('d=>window.view(d)',dir)
            tab.screenshot(path=f'previews/{name}-{angle}.jpg',quality=94)
        if name in ('dump-truck','excavator'):
            tab.evaluate('a=>window.pose(...a)',[0,3.24,[-.56,.42,1]] if name=='dump-truck' else [0,2.65,[-.23,.45,-1]])
            tab.screenshot(path=f'previews/{name}-action.jpg',quality=94)
        print(name,flush=True)
    b.close()
srv.shutdown()
