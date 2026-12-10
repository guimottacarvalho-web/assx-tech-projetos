#!/usr/bin/env python3
"""QA isolado: inicia um PHP local com dados temporários. Não aponta para produção."""
import os, pathlib, subprocess, tempfile, time, uuid, csv, io, json, socket
import requests
from bs4 import BeautifulSoup
root=pathlib.Path(__file__).resolve().parents[1]
passed=[]
def ok(name, value):
    assert value, name
    passed.append(name); print('PASS',name,flush=True)
def soup(r):return BeautifulSoup(r.text,'html.parser')
def form(r, action):
    for f in soup(r).select('form'):
        if f.select_one(f'[name=action][value={action}]'):return f
    raise AssertionError(f'form {action} missing')
def hidden(f):return {x['name']:x.get('value','') for x in f.select('input[type=hidden][name]')}
def send(s,url,r,action,extra=None,follow=True):
    return s.post(url,data={**hidden(form(r,action)),'action':action,**(extra or {})},allow_redirects=follow,timeout=10)
def registration(s,url,u,pw):return send(s,url,s.get(url),'register',{'username':u,'password':pw})
def login(s,url,u,pw):return send(s,url,s.get(url),'login',{'username':u,'password':pw})
def findrow(r,text):return next(x for x in soup(r).select('tbody tr') if text in x.get_text())
def editurl(url,row):return requests.compat.urljoin(url,row.select_one('a[href*=edit]')['href'])
def remove(s,url,row):return s.post(url,data=hidden(row.select_one('form')),timeout=10)
with tempfile.TemporaryDirectory(prefix='assx-qa-') as data:
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
    base=f'http://127.0.0.1:{port}/';env={**os.environ,'ASSX_DATA_DIR':data,'ASSX_ENV':'test','ASSX_REGISTRATION':'open','WHATSAPP_NUMBER':'5531999999999'}
    log=open(root/'tests'/'php-test.log','w+')
    def start():
        p=subprocess.Popen(['php','-d','display_errors=0','-d','expose_php=0','-S',f'127.0.0.1:{port}','-t',str(root/'public')],env=env,stdout=log,stderr=log)
        for _ in range(50):
            try:requests.get(base,timeout=.2);return p
            except requests.RequestException:time.sleep(.1)
        raise RuntimeError('Servidor não iniciou')
    server=start()
    try:
        c=base+'02-prospectflow/';f=base+'03-fincontrol/';a=base+'01-conecta360/';p='TestOnly-'+uuid.uuid4().hex;u='qa'+uuid.uuid4().hex[:10];s=requests.Session();sf=requests.Session()
        ok('Portfólio HTTP 200',requests.get(base).status_code==200)
        ar=requests.get(a);ok('Conecta360 HTTP 200 e número por variável',ar.status_code==200 and '5531999999999' in ar.text)
        ok('JS e CSS públicos',all(requests.get(base+x).status_code==200 for x in ['01-conecta360/flow.js','assets/ui.js','assets/workspace.css']))
        ok('CSP sem unsafe-inline em scripts',"script-src 'self' 'nonce-" in ar.headers['Content-Security-Policy'] and "frame-ancestors 'none'" in ar.headers['Content-Security-Policy'])
        ok('Arquivos privados não acessíveis',('Portfólio' in requests.get(base+'private/base.php').text or requests.get(base+'private/base.php').status_code==404) and requests.get(c+'base.php').status_code==404)
        r=s.get(c);ok('Sessão HttpOnly e SameSite', 'HttpOnly' in r.headers['Set-Cookie'] and 'SameSite=Lax' in r.headers['Set-Cookie'])
        ok('CSRF rejeitado',s.post(c,data={'action':'demo','csrf':'wrong'}).status_code==403)
        ok('Senha curta rejeitada','senha inválida' in registration(s,c,u,'shortpass').text)
        r=registration(s,c,u,p);ok('CRM cadastro de conta e estado vazio','Carteira de prospecção' in r.text and 'Nenhum lead encontrado' in r.text)
        x={'id':'','empresa':'QA <script>alert(1)</script>','contato':'=1+1','canal':'WhatsApp','stage':'Agendado','date':'2026-12-10','value':'2500.15','notes':'Observação fictícia','fit':'40','urgency':'35','access':'25'}
        bad={**x,'value':'1e3'};ok('CRM rejeita notação exponencial','Confira os campos' in send(s,c,r,'save',bad).text)
        ok('CRM rejeita score inválido','Confira os campos' in send(s,c,r,'save',{**x,'fit':'41'}).text)
        ok('CRM rejeita data inexistente','Confira os campos' in send(s,c,r,'save',{**x,'date':'2026-02-30'}).text)
        data1={**hidden(form(r,'save')),**x};r=s.post(c,data=data1);ok('CRM cria lead e valor exato','R$ 2.500,15' in r.text and 'Score: 100/100' in r.text)
        ok('CRM saída escapa XSS','&lt;script&gt;alert(1)&lt;/script&gt;' in r.text and '<script>alert(1)</script>' not in r.text)
        ok('CRM rejeita reenvio duplicado',s.post(c,data=data1).status_code==409)
        row=findrow(r,'QA <script>');eu=editurl(c,row);er=s.get(eu);ed={**hidden(form(er,'save')),**{**x,'value':'3000.25','empresa':'QA revisado'}};ed['id']=hidden(form(er,'save'))['id'];r=s.post(c,data=ed);ok('CRM edita lead e pipeline','QA revisado' in r.text and 'R$ 3.000,25' in r.text)
        ok('CRM rejeita edição obsoleta',s.post(c,data=ed).status_code==409)
        csvr=s.get(c+'?export=1');rows=list(csv.reader(io.StringIO(csvr.content.decode('utf-8-sig')),delimiter=';'));ok('CRM exportação CSV, moeda e fórmula neutralizada',rows[1][0]=='QA revisado' and rows[1][1]=="'=1+1" and rows[1][5]=='3000,25')
        ok('CRM filtro etapa', 'QA revisado' not in soup(s.get(c+'?stage=Novo')).select_one('tbody').get_text())
        ok('CRM query em array não quebra',s.get(c+'?q[]=abc&stage[]=a').status_code==200)
        s2=requests.Session();r2=registration(s2,c,u+'b',p);ok('Isolamento de contas CRM','QA revisado' not in r2.text)
        ok('CRM ID de outra conta rejeitado',send(s2,c,r2,'save',{**x,'id':ed['id'],'rev':ed['rev']}).status_code==409)
        send(s,c,r,'logout');r=login(s,c,u,p);ok('CRM persistência após logout/login','QA revisado' in r.text)
        fr=registration(sf,f,u,p);ok('FinControl conta vazia','Extrato mensal' in fr.text and 'Nenhum lançamento neste mês' in fr.text)
        fin={'id':'','name':'QA receita','type':'Receita','cat':'Serviços','date':'2026-12-10','amount':'3500.11'}
        fr=send(sf,f,fr,'save',fin);ok('FinControl receita','R$ 3.500,11' in fr.text)
        bad={**fin,'amount':'0.001'};ok('FinControl rejeita milésimos','Confira descrição' in send(sf,f,fr,'save',bad).text)
        fr=send(sf,f,fr,'save',{**fin,'name':'QA despesa','type':'Despesa','cat':'Moradia','amount':'1800.09'});ok('FinControl despesa e saldo exatos','R$ 1.700,02' in fr.text and 'R$ 399,91' in fr.text)
        fr=send(sf,f+'?month=2026-12',fr,'budget',{'budget':'2000'});ok('FinControl orçamento por mês','R$ 199,91' in fr.text)
        jan=sf.get(f+'?month=2027-01');ok('FinControl orçamento de outro mês independente','R$ 2.200,00' in jan.text and 'QA despesa' not in jan.text)
        row=findrow(fr,'QA despesa');er=sf.get(editurl(f,row));fr=send(sf,f+'?month=2026-12',er,'save',{**fin,'id':hidden(form(er,'save'))['id'],'name':'QA despesa alterada','type':'Despesa','cat':'Moradia','amount':'1900.10'});ok('FinControl edição e saldo','R$ 1.600,01' in fr.text)
        cv=sf.get(f+'?month=2026-12&export=1');rr=list(csv.reader(io.StringIO(cv.content.decode('utf-8-sig')),delimiter=';'));ok('FinControl CSV mês selecionado',len(rr)==3 and any('1900,10' in row for row in rr))
        ok('FinControl query em array não quebra',sf.get(f+'?month[]=x').status_code==200)
        send(sf,f,fr,'logout');fr=login(sf,f,u,p);ok('FinControl persistência após novo login','QA despesa alterada' in sf.get(f+'?month=2026-12').text)
        server.terminate();server.wait();server=start();s=requests.Session();sf=requests.Session();r=login(s,c,u,p);fr=login(sf,f,u,p);fr=sf.get(f+'?month=2026-12');ok('Dados recuperados após reiniciar PHP','QA revisado' in r.text and 'QA despesa alterada' in fr.text)
        r=remove(s,c,findrow(r,'QA revisado'));ok('CRM exclusão restaura estado vazio','Nenhum lead encontrado' in r.text)
        fr=remove(sf,f+'?month=2026-12',findrow(fr,'QA despesa alterada'));ok('FinControl exclusão e recálculo','QA despesa alterada' not in fr.text and 'R$ 3.500,11' in fr.text)
        demo=requests.Session();dr=send(demo,c,demo.get(c),'demo');ok('Modo demo mantém amostra original','Aurora Labs' in dr.text and 'R$ 3.900,00' in dr.text)
        # Check underlying data is unchanged on read-only GET.
        files=list(pathlib.Path(data,'02-prospectflow').glob('[a-f0-9]*.json'));times={x:x.stat().st_mtime_ns for x in files};s.get(c);ok('GET não regrava contas',all(x.stat().st_mtime_ns==v for x,v in times.items()))
        # Corrupt a copy of a QA account and check fail-closed, no overwrite.
        import hashlib
        cp=pathlib.Path(data,'02-prospectflow',hashlib.sha256(u.encode()).hexdigest()+'.json');cp.write_text('{broken');ok('JSON corrompido retorna 503 sem sobrescrever',s.get(c).status_code==503 and cp.read_text()=='{broken')
        baduser='limit'+uuid.uuid4().hex[:6];t=requests.Session();response=t.get(c)
        for i in range(11):response=send(t,c,response,'login',{'username':baduser,'password':'IncorrectPassword123'})
        ok('Rate limiting: bloqueio após 10 tentativas por usuário',response.status_code==429)
        print(f'TOTAL: {len(passed)} aprovados',flush=True)
    finally:
        server.terminate();server.wait();log.close()
