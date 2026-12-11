#!/usr/bin/env python3
"""Offline rendered DOM checks using HTML obtained from PHP through requests. No browser network navigation; storage persistence and browser downloads are not certified here."""
import os,pathlib,subprocess,tempfile,time,socket,re
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=pathlib.Path(os.getenv('ASSX_SCREENSHOTS',ROOT/'tests'/'screenshots'));OUT.mkdir(exist_ok=True,parents=True);count=0

def ok(name,value):
 global count
 assert value,name
 count+=1;print('PASS',name,flush=True)

def materialize(page,response,base):
 soup=BeautifulSoup(response.text,'html.parser');scripts=[]
 for script in soup.select('script'):
  scripts.append(requests.get(requests.compat.urljoin(response.url,script['src'])).text if script.get('src') else script.get_text());script.decompose()
 for link in soup.select('link[rel=stylesheet]'):
  css=requests.get(requests.compat.urljoin(response.url,link['href'])).text
  css=re.sub(r'@import\s+url\(["\']?([^"\')]+)["\']?\);',lambda m:requests.get(requests.compat.urljoin(response.url,m[1])).text,css)
  style=soup.new_tag('style');style.string=css;link.replace_with(style)
 # Disable native navigation in the offline DOM; test links by inspecting their href.
 page.set_content(str(soup));
 for code in scripts:page.add_script_tag(content=code)

def demo(session,url):
 r=session.get(url);f=BeautifulSoup(r.text,'html.parser').select_one('form:has(button[value=demo])');csrf=f.select_one('[name=csrf]')['value'];return session.post(url,data={'csrf':csrf,'action':'demo'})
with tempfile.TemporaryDirectory() as data:
 sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();base=f'http://127.0.0.1:{port}/';server=subprocess.Popen(['php','-S',f'127.0.0.1:{port}','-t',str(ROOT/'public')],env={**os.environ,'ASSX_ENV':'test','ASSX_DATA_DIR':data,'WHATSAPP_NUMBER':'5531999999999','ASSX_REGISTRATION':'open'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(50):
   try:requests.get(base,timeout=.2);break
   except requests.RequestException:time.sleep(.1)
  crm=demo(requests.Session(),base+'02-prospectflow/');fin=demo(requests.Session(),base+'03-fincontrol/');con=requests.get(base+'01-conecta360/');home=requests.get(base+'index.php');pages={'portfolio':home,'conecta':con,'crm':crm,'fin':fin}
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server']);ctx=browser.new_context(viewport={'width':1440,'height':1000},color_scheme='light');page=ctx.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   materialize(page,home,base);ok('Portfólio V4 renderizado','workspace inteligente' in page.locator('h1').inner_text());page.wait_for_timeout(250);page.screenshot(path=str(OUT/'portfolio-light.png'),full_page=True);page.get_by_role('button',name='Alternar tema claro, escuro ou sistema').click();page.get_by_role('button',name='Alternar tema claro, escuro ou sistema').click();ok('Tema escuro ativado',page.locator('html').get_attribute('data-theme')=='dark');page.wait_for_timeout(250);page.screenshot(path=str(OUT/'portfolio-dark.png'),full_page=True);page.keyboard.press('Control+k');ok('Command Palette abre pelo teclado',page.locator('dialog').is_visible());page.locator('dialog input').fill('prospect');ok('Busca de atalho e destino',page.locator('.command-item').count()==1 and page.locator('.command-item').get_attribute('href')=='/02-prospectflow/');page.keyboard.press('Escape');page.wait_for_timeout(100);ok('Escape fecha Command Palette',not page.locator('dialog').is_visible())
   page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));materialize(page,crm,base);ok('CRM demo renderizado',page.locator('tr[data-lead]').count()==3);page.locator('#live-search').fill('Aurora');ok('Busca instantânea CRM',page.locator('tr[data-lead]:visible').count()==1);page.locator('#live-search').fill('inexistente');ok('Estado vazio dos filtros',page.locator('#live-empty').is_visible());page.get_by_role('button',name='Limpar filtros rápidos').click();page.wait_for_timeout(100);ok('Limpeza dos filtros',page.locator('tr[data-lead]:visible').count()==3);page.locator('#live-sort').select_option('value');ok('Ordenação por valor','Vértice' in page.locator('tr[data-lead]').first.inner_text());page.locator('#live-stage').select_option('Agendado');ok('Filtro por etapa',page.locator('tr[data-lead]:visible').count()==1);page.locator('#live-stage').select_option('');page.locator('#fit').fill('40');page.locator('#urgency').fill('35');page.locator('#access').fill('25');ok('Score prévio calculado',page.locator('#score-output').inner_text()=='100/100');page.locator('#live-score').select_option('70');ok('Filtro mínimo de score',page.locator('tr[data-lead]:visible').count()==0);page.get_by_role('button',name='Limpar filtros rápidos').click();page.wait_for_timeout(100);page.wait_for_timeout(250);page.screenshot(path=str(OUT/'crm-light.png'),full_page=True);page.evaluate("window.assxTheme.set('dark')");page.wait_for_timeout(250);page.screenshot(path=str(OUT/'crm-dark.png'),full_page=True)
   page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));materialize(page,fin,base);ok('FinControl seis meses',page.locator('.chart-month').count()==6);page.locator('#evolucao summary').click();ok('Tabela de valores acessível',page.locator('#evolucao tbody tr').count()==6 and 'R$ 1.700,00' in page.locator('#evolucao tbody tr').last.inner_text());page.wait_for_timeout(250);page.screenshot(path=str(OUT/'fin-light.png'),full_page=True);page.evaluate("window.assxTheme.set('dark')");page.wait_for_timeout(250);page.screenshot(path=str(OUT/'fin-dark.png'),full_page=True)
   page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));materialize(page,con,base);page.locator('#chatbody input').fill('Pessoa QA');page.get_by_role('button',name='Continuar').click();page.get_by_role('button',name='Fazer diagnóstico de conectividade').click();page.locator('#chatbody input').fill('Empresa QA');page.get_by_role('button',name='Continuar').click();page.get_by_role('button',name='Ainda não sei').click();page.get_by_role('button',name='Crítico — operação ou atendimento para').click();page.get_by_role('button',name='Semanalmente ou mais').click();page.get_by_role('button',name='Não possui / não sabe').click();ok('Conecta diagnóstico real no Chromium','ALTO (9/9)' in page.locator('#chatbody').inner_text());ok('WhatsApp destino e texto','5531999999999' in page.locator('a[href*="wa.me"]').get_attribute('href'));ok('Ação de download presente',page.get_by_role('button',name='Baixar relatório de diagnóstico (.txt)').is_visible());page.evaluate("window.__report=null; URL.createObjectURL=(blob)=>{window.__report=blob;return 'blob:offline-report-test'}; URL.revokeObjectURL=()=>{}; HTMLAnchorElement.prototype.click=function(){window.__reportName=this.download};");page.get_by_role('button',name='Baixar relatório de diagnóstico (.txt)').click();ok('Conteúdo TXT do relatório gerado',page.evaluate("async()=>window.__reportName==='conecta360-diagnostico.txt' && (await window.__report.text()).includes('Empresa QA') && (await window.__report.text()).includes('9/9')"));page.wait_for_timeout(250);page.screenshot(path=str(OUT/'conecta-light.png'),full_page=True)
   for w in [320,390,768,1440]:
    page.set_viewport_size({'width':w,'height':900})
    for name,response in pages.items():
     page.close();page=ctx.new_page();page.set_viewport_size({'width':w,'height':900});page.on('pageerror',lambda e:errors.append(str(e)));materialize(page,response,base);ok(f'{name} {w}px sem overflow horizontal',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
     if w==390:page.wait_for_timeout(250);page.screenshot(path=str(OUT/f'{name}-mobile.png'),full_page=True)
   ok('Sem exceções JS nas páginas testadas',not errors);print(f'TOTAL: {count} aprovados');browser.close()
 finally:server.terminate();server.wait()
