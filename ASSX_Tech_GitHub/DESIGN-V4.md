# V4 · Premium Edition — decisões de front-end

## Escopo
Refatoração incremental da V3.1 Light: PHP, HTML, CSS e JavaScript nativo, sem dependências externas de execução. Os endpoints, os arquivos privados, o armazenamento JSON e as regras do servidor permanecem compatíveis com a V3.1. A V4 é uma demonstração educacional, não uma certificação de produção comercial.

## Decisões para a defesa técnica
- Design system compartilhado em `public/assets/premium.css`, com superfícies, tokens semânticos, estados de foco, contraste, responsividade e preferência de movimento reduzido. Mantém identidade por produto. Light/Dark/Sistema com `theme.js`; apenas a preferência visual é escrita em LocalStorage.
- `ui.js`: atalhos Ctrl/Cmd+K, busca de comandos, setas, Enter e Esc; diálogo nativo, feedback por região aria-live, estado ocupado em formulários POST, proteção contra envio repetido no cliente. A proteção do servidor continua independente. Mensagens de erro permanecem visíveis no conteúdo, sem depender de toasts temporários. Não há skeleton artificial: as páginas são renderizadas no servidor, sem carregamento de listas assíncronas.
- ProspectFlow: filtros client-side dos registros carregados, busca sem distinção de acentos, ordenação, filtros por score e pendência, preview de score em tempo real. Filtros GET do servidor continuam disponíveis sem JS; quando a página já veio filtrada, há link para carregar toda a carteira. Os indicadores e CSV sempre usam a carteira completa, não só a seleção rápida.
- FinControl: série temporal dos seis meses terminando no mês escolhido, somada em centavos no PHP. Gráfico visual e tabela de dados acessível. Amostras históricas só são inseridas em uma nova sessão de demonstração. Contas reais continuam sem dados de exemplo.
- Conecta360: resumo de diagnóstico exportável em TXT, Blob local, sem armazenamento do nome da empresa pelo fluxo nem envio automático. O WhatsApp continua sendo um link com texto preenchido, não uma API. O relatório é indicativo.

## Validação realizada
40 testes HTTP locais, 38 cenários JS com DOM simulado, 36 verificações no Chromium com HTML e assets obtidos do servidor PHP e carregados diretamente no DOM (114 verificações somadas; não são casos mutuamente exclusivos). As quatro páginas foram medidas em 320, 390, 768 e 1440 px sem overflow horizontal da página; tabelas e kanban podem ter rolagem interna. O script de navegador verificou conteúdo do Blob com captura do método de download, não o salvamento real no disco. O navegador bloqueia navegação HTTP local neste ambiente; não foi possível certificar LocalStorage em origem real, navegação por links, download nativo, testes públicos ou auditoria WCAG integral. Os screenshots são renderizações locais reais do HTML produzido, não mockups. Nenhum dado de produção foi modificado.

## Próxima publicação
1. Use a branch `homologacao-v3` (não `main`). Na raiz do repositório, envie a pasta `ASSX_Tech_GitHub` contida neste pacote, evitando nível duplicado. Ela contém também a página `public/index.html` sincronizada para substituir o arquivo legado que havia permanecido na branch. O Dockerfile prioriza `index.php`.
2. Confirme o commit e o deploy SUCCESS no Railway de homologação. Mantenha a configuração de Apache do Dockerfile e o volume isolado, as variáveis de ambiente atuais e a porta 80.
3. Teste as quatro páginas em uma janela anônima: tema salvo após recarregar e trocar página, Ctrl+K/Enter/Esc, filtros e CSV, cadastro/edição/exclusão, login/logout, persistência, cálculo e histórico, download TXT e abertura do WhatsApp sem envio involuntário. Confira desktop e celular físico.
4. Antes de promover à produção, faça backup verificável do volume original. A V3/V4 mantém alterações de dados de orçamento que a versão anterior não interpreta integralmente; não basta reverter o código. Faça teste de migração e restauração, preserve domínio e volume originais. Não faça merge em main enquanto esses pontos estiverem pendentes.

Use dados fictícios. O pacote não contém credenciais nem o telefone pessoal configurado no Railway. O cadastro aberto é destinado à avaliação. Para uso comercial real, adote armazenamento transacional, gestão de contas, política de privacidade, backups verificáveis, monitoramento e auditorias de segurança/acessibilidade.
