# Publicação no Railway

Pacote com os três projetos PHP existentes, reunidos em um único serviço para reduzir consumo de recursos. O domínio terá três caminhos independentes.

1. Extraia este ZIP e use o conteúdo da pasta como raiz de um projeto/repositório. O Dockerfile deve ficar na raiz.
2. Crie um serviço Railway a partir do repositório ou use `railway up` na pasta extraída com a CLI autenticada. Não envie credenciais no repositório.
3. Configure uma variável `PORT=80` e gere um domínio HTTPS público em Settings > Networking, apontando para a porta 80.
4. Adicione um volume persistente montado em `/var/lib/assx-data`. O script inicial configura as permissões. Não exponha essa pasta por HTTP.
5. Verifique os três caminhos `/01-conecta360/`, `/02-prospectflow/` e `/03-fincontrol/` no domínio gerado. Esses são caminhos, não URLs publicadas. Teste em janela anônima, incluindo WhatsApp, modo demonstração, cadastro, login e persistência após novo acesso e redeploy.
6. Use apenas dados fictícios. O WhatsApp autorizado permanece configurado no código e será público. Não envie senhas por chat. Confirme os limites do plano, os créditos e se três caminhos no mesmo domínio são aceitos pela banca; caso exija domínios distintos, serão necessários serviços/domínios separados.

O pacote não foi executado em Docker ou publicado remotamente neste ambiente. Confira o relatório e limitações no LEIA-ME-ORIGINAL.txt. A aplicação é uma demonstração, não um produto auditado para produção.

O numero de WhatsApp deve ser definido em WHATSAPP_NUMBER no Railway; nao o inclua no repositorio.
