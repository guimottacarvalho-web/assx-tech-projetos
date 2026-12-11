# ASSX · Portfólio V4 Premium Edition.1 Light

Versão consolidada para **homologação e publicação demonstrativa**. Três aplicações PHP 8.4, sem dependências de execução externas, em um serviço Railway. Não substitui uma auditoria de produção independente. Use somente dados fictícios.

## Estrutura

- `public/`: única raiz HTTP, incluindo portfólio, Conecta360, ProspectFlow, FinControl e ativos estáticos.
- `private/`: autenticação, validação, armazenamento, cabeçalhos e utilitários compartilhados. Nunca publique essa pasta como raiz HTTP.
- `Dockerfile`, `start-assx.sh`: Apache/PHP, inicialização e permissões.
- `tests/`: testes reproduzíveis e resultados locais.
- `AUDITORIA.md`: escopo, achados, regras, testes, riscos e decisão de publicação.

## Rodar localmente

PHP 8.4 (CLI), Node 22 ou compatível e Python 3 com `requests` e `beautifulsoup4` para QA. Não há Composer nem npm necessários para usar os sistemas. No terminal, dentro de `ASSX_Tech_GitHub`:

```sh
php -S 127.0.0.1:8080 -t public
```

Acesse http://127.0.0.1:8080/ . Por padrão, dados de teste ficam em `assx-private-data/`, fora de `public/`. Não use o servidor CLI para produção. Para definir o telefone, configure `WHATSAPP_NUMBER` no ambiente (somente dígitos, incluindo código de país). Sem ele, o fluxo abre o WhatsApp sem destinatário fixo e informa isso.

## Publicação no Railway existente (sem trocar os links)

1. Antes de alterar a branch `main`, registre o commit e as configurações atuais, e faça backup do volume de dados. O volume contém arquivos de contas; proteja o backup, não o coloque no GitHub. Não apague o volume. Se não houver backup verificável, não migre contas reais.
2. Extraia o ZIP. No repositório `guimottacarvalho-web/assx-tech-projetos`, substitua o conteúdo de `ASSX_Tech_GitHub` pelo conteúdo da pasta de mesmo nome no pacote. Preserve o nível de pastas; não crie `ASSX_Tech_GitHub/ASSX_Tech_GitHub`. Remova o antigo `public/index.html` e `LEIA-ME-ORIGINAL.txt` (substituídos). Preferível: branch de revisão e commit único, usando GitHub Desktop ou Git. Revise antes de mesclar com `main` (Railway publica automaticamente). Não publique arquivos de dados, logs privados ou senhas.
3. No Railway, serviço `assx-projetos` > Settings: confirme `Root Directory=/ASSX_Tech_GitHub`, porta 80, volume `/var/lib/assx-data` e healthcheck `/`. **Remova a configuração customizada Start Command anterior**, que força `php -S`. Deixe o Dockerfile fornecer o CMD `/usr/local/bin/start-assx`. Faça essa mudança em homologação primeiro; o ambiente anterior teve conflito de MPM do Apache. A nova imagem desabilita event/worker, habilita prefork e verifica a configuração na inicialização. A compilação/inicialização em Docker ainda precisa de teste no Railway.
4. Variáveis: `PORT=80`, `ASSX_DATA_DIR=/var/lib/assx-data`, `ASSX_ENV=production`, `WHATSAPP_NUMBER` (já configurado na versão atual; confirme sem publicar o valor no GitHub), `ASSX_REGISTRATION=open` para permitir criação de contas fictícias durante a avaliação, ou `closed` para bloquear novos cadastros; login e demo permanecem disponíveis. O cadastro aberto tem limites simples, não é adequado a exposição pública ilimitada. Use HTTPS.
5. Não crie outro domínio nem outro volume para substituir os existentes. Homologue com um volume separado e dados fictícios; valide `GET /` 200 e os três caminhos abaixo. Só então promova para o ambiente público, preservando volume e domínio.
6. Faça os testes abaixo em janela anônima, confirme que a página contém `Versão 3.1 · Light` na raiz, valide dados de conta antiga (somente fictícios) e backup/restauração. Confirme que o arquivo `private/base.php` não é acessível pela internet. Se falhar, restaure o commit/configuração anterior; não apague os dados. Não faça rollback para a versão anterior após mudanças de orçamento sem avaliar compatibilidade de dados (a versão antiga não interpreta limites por mês).

Links existentes:
- https://assx-projetos-production.up.railway.app/01-conecta360/
- https://assx-projetos-production.up.railway.app/02-prospectflow/
- https://assx-projetos-production.up.railway.app/03-fincontrol/

## QA reproduzível

```sh
python -m pip install requests beautifulsoup4
python tests/qa_http.py
node tests/qa_flow.js
```

A suíte HTTP cria dados temporários e reinicia o PHP local; a suíte JS testa o código de atendimento em DOM simulado. Nenhuma mensagem é enviada. Teste manual: login, demo, cadastro/edição/exclusão de registros, exportação, logout/login, orçamento de dois meses, diagnóstico baixo/moderado/alto e abertura da mensagem WhatsApp sem envio automático. Verifique desktop e celular (320/375/768/1440 px), teclado, foco, leitor de tela e contraste. Consulte `AUDITORIA.md` para a decisão de release.

## Operação

O desenho atual usa JSON com trava por conta e gravação atômica, uma réplica e volume privado. Não escalonar horizontalmente. Limite de 1.000 registros por conta; limite de cadastro e login no servidor. Contas de teste não são apagadas automaticamente. Para uso empresarial com dados reais, adote banco transacional, backups/restauração testados, gestão de contas, política de privacidade, monitoramento, testes de carga e segurança independentes. Não divulgue o número de WhatsApp se não desejar recebimento público. As páginas usam `noindex` intencionalmente por serem demonstrações; não é controle de acesso.

## Redesign V3.1 Light

Veja `DESIGN-V31.md` para as mudanças visuais, resultados de QA e instruções de homologação. A versão original publicada não foi alterada.


## V4 · Front-end e UX
Consulte [DESIGN-V4.md](DESIGN-V4.md) para as quatro novas funcionalidades, instruções de homologação e resultados de QA. A V4 ainda não foi publicada. Para a suíte local de renderização, instale Playwright para Python e tenha Chromium disponível: `python tests/qa_render.py` (defina `CHROMIUM_PATH` se necessário). `tests/qa_browser.py` requer navegação HTTP real; não passou neste ambiente por bloqueio administrativo. Os resultados locais não certificam produção.
