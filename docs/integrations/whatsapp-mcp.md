# WhatsApp MCP: integração com o Jarvis

Pesquisa de referência em 19/12/2026. Este documento seleciona uma opção candidata e descreve como integrá-la; não afirma que o WhatsApp já está conectado.

## Candidato para WhatsApp pessoal

**Fork com atualizações e correções de segurança:** https://github.com/o0mohd0o/whatsapp-mcp

O projeto informa que atualizou a biblioteca whatsmeow para uma versão de outubro de 2026 e corrigiu um problema de segurança na API REST da bridge, que antes poderia ficar acessível na rede local sem autenticação. A implementação conecta a conta como dispositivo vinculado, semelhante ao WhatsApp Web, e oferece leitura/pesquisa de mensagens e envio por ferramentas MCP.

Alternativa descrita como fork mantido e compatível: https://github.com/quauhtlimtz/whatsapp-mcp

Projeto original e referência de arquitetura: https://github.com/lharries/whatsapp-mcp

## MCP oficial da Meta

https://mcp.facebook.com/whatsapp_business_tools

É destinado à WhatsApp Business Platform/API, não à leitura geral das conversas pessoais do aplicativo WhatsApp do telefone. A disponibilidade pode depender do acesso de desenvolvedor e do estágio de rollout.

## Arquitetura de integração no Jarvis

WhatsApp (dispositivo vinculado)
→ bridge isolada, executada no PC/servidor confiável
→ banco local SQLite protegido
→ servidor MCP com autenticação
→ Jarvis MCP Gateway
→ agente autorizado a pesquisar, resumir, redigir ou enviar mensagens.

Não exponha bridge, banco, QR de pareamento ou endpoint MCP à internet aberta. Use localhost ou túnel privado autenticado, mantenha tokens fora do Git e aplique allowlist de ferramentas.

## Etapas sugeridas

1. Revisar README, licença, dependências, atividade e segurança do fork antes de parear a conta real.
2. Rodar inicialmente em modo somente leitura e em um ambiente separado.
3. Parear via QR como dispositivo vinculado; proteger e monitorar a sessão.
4. Criar adaptador MCP no Jarvis e testar busca, leitura e resumo.
5. Adicionar envio apenas depois de testes; exigir confirmação para envio em massa, grupos, mídia e mensagens sensíveis.
6. Implementar logs sem gravar conteúdo privado desnecessário, controles para apagar cache e desligamento/revogação.
7. Integrar voz: transcrição → intenção → ferramenta autorizada → resposta falada; wake word e microfone contínuo exigem app/serviço Android nativo e permissões do sistema.

## Limitações e riscos

- O fork usa protocolo de dispositivo vinculado não oficial; mudanças do WhatsApp podem quebrar compatibilidade e o uso pode ter implicações nos termos do serviço.
- O servidor pode ler e enviar mensagens conforme as ferramentas e permissões concedidas; prompt injection em mensagens recebidas pode tentar induzir o agente a exfiltrar dados ou enviar mensagens.
- MCP não conecta automaticamente ChatGPT, Claude ou Meta Muse às suas assinaturas. Cada provedor precisa de API/endpoint e credenciais permitidas, ou de um cliente que suporte o conector.
- Não existe garantia de conexão contínua ou wake word 100% ativa no Android; bateria, permissões, rede e políticas do sistema afetam a disponibilidade.

## Estado

Referência e plano registrados. Ainda falta auditar o código do fork, integrar o cliente MCP ao OpenJarvis, configurar credenciais de forma segura e realizar testes reais. Não parear a conta pessoal antes da revisão.
