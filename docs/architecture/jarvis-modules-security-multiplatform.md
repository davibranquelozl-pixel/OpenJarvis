# OpenJarvis-Xavier: arquitetura de módulos e segurança

> Documento de arquitetura inicial para evoluir o OpenJarvis como assistente pessoal multiplataforma. Esta proposta não afirma que as funcionalidades já estão implementadas.

## Objetivos

- Reaproveitar o núcleo do OpenJarvis e evoluí-lo em vez de duplicar todo o framework.
- Compartilhar lógica, agentes, ferramentas e configuração entre desktop e Android, com adaptadores específicos por plataforma.
- Ajustar uso de RAM, CPU, GPU, bateria e rede ao hardware detectado.
- Permitir módulos plugáveis, com permissões explícitas e isolamento.
- Integrar provedores de IA via adaptadores; a integração depende de APIs, OAuth ou endpoints autorizados, não apenas de uma assinatura de chat.

## Módulos propostos

### 1. Jarvis Core
Orquestra sessões, contexto, memória, eventos, roteamento de modelos, políticas e ciclo de vida dos módulos. Deve permanecer pequeno e não carregar modelos pesados automaticamente.

### 2. Architect
Agente de planejamento e engenharia com capacidade de:
- analisar projetos e repositórios autorizados;
- propor arquitetura, mudanças e tarefas;
- criar branches, arquivos e testes em workspace permitido;
- executar testes e reportar diffs, logs e riscos;
- administrar módulos e operações somente dentro do escopo de permissão concedido.

Acesso amplo não significa acesso silencioso a credenciais, dados privados, contas ou produção. Operações destrutivas, publicação, mudança de permissões e acesso externo exigem confirmação.

### 3. Lab / High-Risk Sandbox
Ambiente para experimentos avançados e código potencialmente perigoso:
- sem acesso padrão ao host, arquivos pessoais, tokens ou rede;
- container/VM ou sandbox com limites de CPU, RAM, disco, tempo e processos;
- ferramentas e dados sintéticos ou explicitamente montados;
- logs completos e desligamento automático;
- saída do sandbox revisada antes de ser aplicada ao projeto principal.

Este módulo pode explorar ideias com menos restrições operacionais, mas continua sujeito a limites legais, éticos e de segurança. Não deve existir um “modo sem nenhuma proteção” conectado ao computador real.

## Duas barreiras de proteção para o Lab

1. **Barreira de identidade e autorização:** autenticação forte, senha não armazenada em texto puro, segundo fator (passkey/TOTP quando possível), sessão curta e confirmação contextual para elevar privilégios.
2. **Barreira técnica:** sandbox separada, permissões mínimas, deny-by-default para rede/arquivos/execução, limites de recursos, auditoria e botão de interrupção.

Senha + segundo fator protege quem pode ativar o modo; sandbox protege o sistema mesmo se a sessão for comprometida. As duas são necessárias.

## Adaptadores de IA

Interface comum de provedor com capacidades declaradas:
- chat e streaming;
- tool/function calling;
- visão/áudio quando suportados;
- contexto máximo e custo estimado;
- disponibilidade, timeout e política de privacidade.

Provedores iniciais planejados: modelos locais, OpenAI, Anthropic e integração Meta/Muse apenas se houver endpoint oficial e acesso autorizado. Grok e outros entram depois como plugins. O roteador escolhe o provedor segundo tarefa, privacidade, latência, custo e disponibilidade. Chaves ficam em vault/keystore, nunca em código ou logs.

## Arquitetura multiplataforma

- **Core compartilhado:** Python/OpenJarvis para orquestração e agentes onde for viável.
- **Desktop:** serviço local, interface desktop/web e adaptadores para recursos do sistema.
- **Android:** app nativo para permissões, microfone, wake word, notificações e bateria; comunicação autenticada com o Core local ou remoto. PWA sozinha não é suficiente para wake word confiável em background.
- **Transporte:** API local autenticada e MCP para ferramentas/serviços. MCP é uma camada de integração de ferramentas, não uma forma automática de acessar apps ou assinaturas de IA.
- **Sincronização:** opt-in, criptografada e com controle por dispositivo; modo local continua funcionando sem cloud.

## Perfil adaptativo de recursos

Detectar RAM disponível, CPU, GPU/NPU, bateria, temperatura, espaço livre e conectividade. Selecionar modelo e concorrência com limites:
- 4 GB RAM: interface e core leves; modelo local muito pequeno ou IA remota; sem carregar múltiplos modelos.
- 8 GB RAM: modelo quantizado compacto, uma inferência por vez e cache limitado.
- 16 GB RAM: modelos locais médios conforme memória de GPU e contexto.
- 32 GB RAM: modelos maiores e mais paralelismo, sempre medidos e configuráveis.

O sistema deve degradar com elegância: reduzir contexto/cache, descarregar modelo, colocar tarefa em fila ou usar cloud. “Nunca travar” não é garantia realista; objetivo mensurável é evitar OOM, recuperar falhas e manter o core responsivo.

## Fases de implementação

1. Inventário da estrutura atual, dependências, testes e licenças do OpenJarvis.
2. Core modular, interface de plugin e manifesto de permissões.
3. Perfis de recursos e testes de carga em máquinas de 4/8/16/32 GB.
4. Provider adapters e roteador híbrido.
5. Architect com workspace, diffs, testes e confirmação de ações críticas.
6. Sandbox Lab com duas barreiras, logs e kill switch.
7. API/MCP Gateway com autenticação, allowlist e limites.
8. Cliente Android nativo, wake word local, serviço foreground e recuperação.
9. Testes de segurança, estabilidade, consumo, privacidade e compatibilidade.

## Critérios mínimos de qualidade

- Testes automatizados para módulos, permissões, roteamento e recuperação.
- Nenhum segredo em código, arquivos de configuração versionados ou logs.
- Ações críticas com confirmação e trilha de auditoria.
- Limites de recursos e timeout em toda execução externa.
- Falha de um plugin não derruba o Core.
- Métricas de RAM, CPU, latência, erro e consumo de bateria.
- Releases reproduzíveis e rollback de mudanças.

## Estado

Este documento registra a direção técnica. A implementação real exige inspeção de cada subsistema do upstream, decisões de compatibilidade e testes; não representa APK, wake word ou sandbox já funcionais.
