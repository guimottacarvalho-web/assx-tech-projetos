# Auditoria técnica · ASSX V3

## Escopo e evidências

Conecta360, ProspectFlow e FinControl do pacote GitHub previamente enviado. Os arquivos de origem (Dockerfile, script de inicialização, núcleo do CRM, páginas CRM/Financeiro e JS de atendimento) foram comparados com os hashes dos arquivos do repositório. O servidor existente foi consultado no Railway: publicação SUCCESS, volume de 100 MB ativo e comando customizado PHP CLI. A V3 não foi publicada nem substituiu a aplicação atualmente online. O código foi revisado e testado localmente. Os 9 testes públicos anteriores dizem respeito à V2, não à V3.

## 1. Achados e correções

| Área | Risco anterior | Mudança V3 |
|---|---|---|
| Persistência | Gravação no shutdown depois da resposta; falha silenciosa | Gravação explícita antes de confirmar operação, arquivo temporário, flush/fsync, rename, erro 503, lock por conta, leitura sem regravação |
| Estrutura | Helpers e dados mal delimitados | Núcleo em `private`, raiz `public`, validação da localização do volume, helpers públicos bloqueados |
| Autenticação | Sessões pouco endurecidas e tentativas ilimitadas | Cookies HttpOnly/SameSite/Secure em produção, IDs regenerados, timeout por inatividade e absoluto, hash PHP, limites de tentativas e cadastro |
| Integridade | IDs inexistentes podiam gerar registros; reenvio e edição concorrente | Validação de ID, nonce assinado para criação, comparação de versão e resposta 409 para conflitos de edição/exclusão |
| Entrada | Datas, arrays inesperados, moedas exponenciais, pontuação inválida | Validação no servidor, restrições de tipo, data e tamanho, limites monetários e score |
| CRM | Soma de valores decimais em ponto flutuante | Entrada em centavos, valores salvos como texto decimal canônico, soma em inteiros; registros numéricos antigos são convertidos para centavos na leitura |
| FinControl | Orçamento alterado globalmente e redirecionamento perdia mês | Limite específico por mês, fallback para valor de referência antigo, mês preservado; receitas/despesas e totais em centavos |
| CSV | Fórmulas em campos textuais | Neutralização de prefixos de fórmula, UTF-8 BOM, delimitador ponto e vírgula |
| XSS e CSRF | Proteção parcial | Escape de HTML, tokens CSRF, DOM textContent, CSP com nonce e cabeçalhos de segurança |
| Arquivos inválidos | JSON inválido podia parecer conta inexistente | Resposta 503 sem sobrescrever o arquivo; validação de estrutura dos dados |
| Deploy | Apache anterior conflitou e PHP CLI virou solução temporária | Docker com prefork explícito e configtest; requer retirada do Start Command e teste real de container |
| Atendimento | Destino fixo/sem explicação e risco de confusão com API | Número via ambiente, verificação de formato, resumo antes de abrir link, fallback explícito, nenhuma transmissão automática, navegação reversível |

## 2. Regras de negócio

- CRM: pipeline aberto = soma dos valores mensais das etapas não encerradas (exclui Ganho e Perdido); ações vencidas/hoje apenas em etapas abertas; agendados = leads na etapa Agendado, não total histórico de reuniões. Score = aderência (0–40) + urgência (0–35) + acesso (0–25), total 0–100; não é probabilidade estatística. Filtros não alteram os indicadores gerais, exportação CRM inclui todos os registros.
- FinControl: saldo = receitas menos despesas do mês; orçamento disponível = limite menos despesas; valores negativos são exibidos quando aplicável. Limite é separado por mês; meses sem configuração herdam referência anterior da conta (R$ 2.200 no exemplo inicial). Exportação limitada ao mês selecionado. Simulador reduz despesas hipoteticamente, arredondando centavos, sem juros/inflação. Nenhuma recomendação de investimento.
- Conecta360: impacto, frequência e ausência de backup recebem 0, 2 ou 3 pontos, total 0–9. 0–3 baixo, 4–6 moderado, 7–9 alto. Recomendações são condicionais e indicativas; não substituem avaliação técnica. Catálogo e região são fictícios. O WhatsApp é redirecionamento com mensagem, não API, automação dentro do aplicativo ou confirmação de entrega.

## 3. Design e acessibilidade

Design system compartilhado nos painéis: neutros refinados, uma cor de marca por produto (azul, verde-petróleo, violeta), tipografia system-ui, bordas finas e grid consistente. Layouts fluidos, cartões e formulários em uma coluna em telas menores, tabela e Kanban com rolagem horizontal interna, foco visível, rótulos explícitos, skip link, mensagens de erro/status e suporte a redução de movimento. Conecta360 recebe novo tratamento do diagrama, cards e assistente. Não foi realizada certificação WCAG, auditoria de leitor de tela ou validação visual em navegador real nesta versão.

## 4. Evidências QA

- `tests/resultado-http.txt`: 40 verificações HTTP aprovadas no PHP CLI local.
- `tests/resultado-flow.txt`: 38 cenários de JavaScript aprovados com DOM simulado, incluindo todas as 27 combinações da pontuação, cinco serviços, FAQ, mapa, retorno, reinício e ausência de telefone.
- Sintaxe PHP e JavaScript verificada. Não há resultado de teste de envio real de WhatsApp na V3. Não há teste de carga, pen test, Docker/Apache real, navegador end-to-end ou deploy V3. O navegador disponível bloqueou navegação para localhost; a suíte HTTP usa requisições locais e a suíte de fluxo usa DOM simulado.

## 5. Riscos residuais e gate de release

- JSON e locks em volume local são adequados a demonstração de baixa carga, não garantem durabilidade em falhas de infraestrutura nem escala multi-réplica. Backup e restauração precisam ser testados; espaço de disco e uso devem ser monitorados. Ausência de backup automatizado confirmado.
- O limitador usa endereço remoto do servidor/proxy, sem confiar em cabeçalhos forjáveis; pode agrupar visitantes atrás do Railway. Limites não substituem WAF ou proteção de abuso e podem causar indisponibilidade sob ataque. Não há MFA, recuperação de senha, verificação de identidade, exclusão de conta pelo usuário ou política de retenção automatizada. Contas antigas criadas com dados fora dos novos limites devem ser revisadas antes da migração; não serão sobrescritas silenciosamente.
- Não houve teste de concorrência com processos reais, embora a versão use travas e detecção de versões obsoletas. A proteção contra reenvio cobre IDs já presentes, não é garantia de idempotência distribuída. Orçamento tem semântica de último ajuste confirmado por mês.
- Sem garantias de SLA, isolamento de infraestrutura, conformidade LGPD ou acessibilidade integral. Validação independente é indispensável para dados reais.
- Gate: backup verificável; ambiente de homologação; Docker/Apache healthcheck; verificação externa HTTPS; cadastro, edição, exclusão, exportação e persistência após redeploy; revisão visual mobile/desktop e teclado; teste manual de WhatsApp com destinatário autorizado; monitoramento e rollback. Publicação de produção comercial não aprovada nesta auditoria. Candidato a homologação demonstrativa aprovado nos testes locais realizados.
