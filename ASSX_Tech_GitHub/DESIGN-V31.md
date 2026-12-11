# V3.1 Light — atualização de interface

## Escopo
- Conecta360: azul suave, hero com diagrama claro, cartões de soluções e atendimento refinados.
- ProspectFlow: verde sálvia, cartões de indicadores, atalhos internos e funil com superfícies claras.
- FinControl: lavanda, filtros e controles financeiros refinados, destaque de saldo e simulador.
- Portfólio: catálogo em três cartões; index.php e index.html apresentam o mesmo visual para compatibilidade com a versão antiga do repositório.
- Tipografia do sistema, sem fontes externas. Nenhuma dependência de execução adicionada. Contraste de texto branco sobre as três cores de ação e das cores de ação sobre seus fundos suaves verificado por cálculo WCAG (>= 4,5:1). Isso não é auditoria integral de acessibilidade.
- Alterações de interface, CSS e HTML; sem mudança de regras de negócio, autenticação, configuração do WhatsApp, Docker ou persistência.

## QA
- PHP lint dos arquivos alterados: aprovado.
- 40 verificações HTTP locais: aprovadas (tests/resultado-http.txt).
- 38 verificações de fluxo JavaScript em DOM simulado: aprovadas (tests/resultado-flow.txt).
- Análise sintática CSS: aprovada no nível das regras principais.
- A renderização em Chromium foi impedida pela política de acesso local do ambiente. Validação visual e responsividade em navegador real (320, 390, 768, 1440 px), contraste de todos os estados e regressão pública ainda pendentes.

## Atualizar somente a homologação
1. Confirme que o GitHub está na branch `homologacao-v3`, não em `main`.
2. Na raiz do repositório, arraste a pasta `ASSX_Tech_GitHub` do pacote de atualização visual. Preserve os caminhos e confirme o commit diretamente em `homologacao-v3`.
3. O Railway de homologação conectado a essa branch poderá publicar automaticamente. Confirme o status SUCCESS e abra https://assx-v3-homologacao.up.railway.app/index.php . Faça testes visuais em desktop e celular e o teste funcional público da V3.
4. Não faça merge com `main` até confirmar homologação, backup e compatibilidade do volume original. Não publique arquivos de dados ou senhas.

O pacote completo também inclui o código auditado anterior e os testes. A atualização visual isolada contém somente os arquivos de interface alterados e este documento. Não altera configurações de hospedagem.
