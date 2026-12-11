#!/usr/bin/env python3
"""Browser regression with temporary data; no external messages or live deployments."""
import os, pathlib, subprocess, tempfile, time, socket
from playwright.sync_api import sync_playwright
import requests
ROOT=pathlib.Path(__file__).resolve().parents[1]; count=0
OUT=pathlib.Path(os.environ.get('ASSX_SCREENSHOTS',ROOT/'tests'/'screenshots'));OUT.mkdir(parents=True,exist_ok=True)
def ok(name, value):
 global count
 assert value,name
 count+=1;print('PASS',name,flush=True)
with tempfile.TemporaryDirectory() as data:
 sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();url=f'http://127.0.0.1:{port}/'
 server=subprocess.Popen(['php','-S',f'127.0.0.1:{port}','-t',str(ROOT/'public')],env={**os.environ,'ASSX_ENV':'test','ASSX_DATA_DIR':data,'WHATSAPP_NUMBER':'5531999999999','ASSX_REGISTRATION':'open'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(40):
   try:requests.get(url,timeout=.2);break
   except requests.RequestException:time.sleep(.1)
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
   context=browser.new_context(viewport={'width':1440,'height':1000},color_scheme='light',accept_downloads=True);page=context.new_page();page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(url+'index.php');ok('Portfólio V4 renderizado',page.locator('h1').inner_text().startswith('Três soluções.'));page.screenshot(path=str(OUT/'portfolio-light.png'),full_page=True)
   page.get_by_role('button',name='Alternar tema claro, escuro ou sistema').click();page.get_by_role('button',name='Alternar tema claro, escuro ou sistema').click();ok('Tema escuro ativado',page.locator('html').get_attribute('data-theme')=='dark');page.reload();ok('Preferência de tema persistida',page.locator('html').get_attribute('data-theme')=='dark');page.screenshot(path=str(OUT/'portfolio-dark.png'),full_page=True)
   page.keyboard.press('Control+k');ok('Command Palette abre pelo teclado',page.locator('dialog').is_visible());page.locator('dialog input').fill('prospect');page.locator('dialog input').press('Enter');page.wait_for_url('**/02-prospectflow/');ok('Command Palette navega para o CRM',page.get_by_role('button',name='Explorar demonstração').is_visible());page.get_by_role('button',name='Explorar demonstração').click();page.wait_for_load_state();ok('CRM demo renderizado',page.locator('tr[data-lead]').count()==3)
   page.locator('#live-search').fill('Aurora');ok('Busca instantânea CRM',page.locator('tr[data-lead]:visible').count()==1 and 'Aurora' in page.locator('tr[data-lead]:visible').inner_text());page.locator('#live-search').fill('inexistente');ok('Estado vazio dos filtros',page.locator('#live-empty').is_visible());page.get_by_role('button',name='Limpar filtros rápidos').click();ok('Limpeza dos filtros',page.locator('tr[data-lead]:visible').count()==3);page.locator('#live-sort').select_option('value');ok('Ordenação por valor', 'Vértice' in page.locator('tr[data-lead]').first.inner_text());page.locator('#live-stage').select_option('Agendado');ok('Filtro por etapa',page.locator('tr[data-lead]:visible').count()==1);page.locator('#live-stage').select_option('');page.locator('#fit').fill('40');page.locator('#urgency').fill('35');page.locator('#access').fill('25');ok('Score prévio calculado',page.locator('#score-output').inner_text()=='100/100');page.locator('#live-score').select_option('70');ok('Filtro mínimo de score',page.locator('tr[data-lead]:visible').count()==0);page.get_by_role('button',name='Limpar filtros rápidos').click();page.screenshot(path=str(OUT/'crm-dark.png'),full_page=True)
   page.evaluate("window.assxTheme.set('light')");page.screenshot(path=str(OUT/'crm-light.png'),full_page=True)
   page.goto(url+'03-fincontrol/');page.get_by_role('button',name='Explorar demonstração').click();page.wait_for_load_state();ok('FinControl seis meses',page.locator('.chart-month').count()==6);page.locator('#evolucao summary').click();ok('Tabela de valores acessível',page.locator('#evolucao tbody tr').count()==6 and 'R$ 1.700,00' in page.locator('#evolucao tbody tr').last.inner_text());page.screenshot(path=str(OUT/'fin-light.png'),full_page=True)
   page.goto(url+'01-conecta360/');page.locator('#chatbody input').fill('Pessoa QA');page.get_by_role('button',name='Continuar').click();page.get_by_role('button',name='Fazer diagnóstico de conectividade').click();page.locator('#chatbody input').fill('Empresa QA');page.get_by_role('button',name='Continuar').click();page.get_by_role('button',name='Ainda não sei').click();page.get_by_role('button',name='Crítico — operação ou atendimento para').click();page.get_by_role('button',name='Semanalmente ou mais').click();page.get_by_role('button',name='Não possui / não sabe').click();ok('Conecta diagnóstico real no Chromium','ALTO (9/9)' in page.locator('#chatbody').inner_text());ok('WhatsApp destino e texto','5531999999999' in page.locator('a[href*="wa.me"]').get_attribute('href'));with_download=page.expect_download()
   with with_download as d:page.get_by_role('button',name='Baixar relatório de diagnóstico (.txt)').click()
   dl=d.value;ok('Download de relatório TXT',dl.suggested_filename=='conecta360-diagnostico.txt' and 'Empresa QA' in pathlib.Path(dl.path()).read_text());page.screenshot(path=str(OUT/'conecta-light.png'),full_page=True)
   # Browser viewport checks: horizontal overflow of the page is prohibited; tables/boards may scroll internally.
   for w in [320,390,768,1440]:
    page.set_viewport_size({'width':w,'height':900});
    for path,name in [('index.php','portfolio'),('01-conecta360/','conecta'),('02-prospectflow/','crm'),('03-fincontrol/','fin')]:
     page.goto(url+path);page.wait_for_load_state();ok(f'{name} {w}px sem overflow horizontal',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
     if w==390:page.screenshot(path=str(OUT/f'{name}-mobile.png'),full_page=True)
   ok('Sem exceções JS nas páginas testadas',not errors);print(f'TOTAL: {count} aprovados');browser.close()
 finally:server.terminate();server.wait()
