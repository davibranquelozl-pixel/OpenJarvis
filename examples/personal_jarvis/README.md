# Perfil pessoal do Jarvis

Este exemplo organiza o OpenJarvis como um assistente de estratégia e execução. Ele separa comportamento, contexto do usuário e memória de projetos:

- **SOUL.md** define comportamento, padrão de qualidade e execução após autorização.
- **USER.md** guarda contexto do usuário, preferências e rotina.
- **MEMORY.md** mantém projetos, decisões, objetivos e próximos entregáveis.
- **executive.md** é uma persona dedicada ao briefing falado do agente `morning_digest`.

Os arquivos USER e MEMORY são modelos. Preencha-os na máquina local; não publique dados pessoais ou credenciais no GitHub.

## Instalação segura

Na raiz do repositório:

```bash
mkdir -p ~/.openjarvis
cp -n examples/personal_jarvis/SOUL.md ~/.openjarvis/SOUL.md
cp -n examples/personal_jarvis/USER.md.example ~/.openjarvis/USER.md
cp -n examples/personal_jarvis/MEMORY.md.example ~/.openjarvis/MEMORY.md
```

O argumento `-n` evita sobrescrever arquivos existentes. Se já tiver arquivos de persona, revise e incorpore manualmente as regras desejadas.

Edite USER.md e MEMORY.md localmente. O OpenJarvis carrega os arquivos de persona persistente no início da conversa; as alterações passam a valer em novas conversas.

## Briefing executivo

O arquivo `configs/openjarvis/prompts/personas/executive.md` define a persona de briefing. O agente procura a persona no checkout do repositório ou em `~/.openjarvis/prompts/personas/`. Para uma instalação local, copie o arquivo para o diretório de configuração antes de usá-lo:

```bash
mkdir -p ~/.openjarvis/prompts/personas
cp -n configs/openjarvis/prompts/personas/executive.md ~/.openjarvis/prompts/personas/executive.md
```

Depois, configure a opção `persona = "executive"` no bloco `[digest]` do seu `~/.openjarvis/config.toml`.

Exemplo de configuração (mescle com o arquivo existente em vez de sobrescrevê-lo):

```toml
[digest]
enabled = true
timezone = "America/Sao_Paulo"
persona = "executive"
honorific = "Senhor"
sections = ["messages", "calendar", "world"]

[digest.messages]
sources = ["gmail", "google_tasks"]

[digest.calendar]
sources = ["gcalendar"]

[digest.world]
sources = ["weather", "hackernews", "news_rss"]
```

Conecte somente fontes que já estejam configuradas. O conector `weather` exige configuração própria; fontes de notícia podem ser fornecidas por RSS. Consulte [Morning Digest](../../docs/user-guide/morning-digest.md) para requisitos, credenciais e comandos de teste. Não coloque tokens ou chaves no arquivo versionado.

O exemplo acima configura a estrutura do briefing, mas não cria conexão automaticamente nem instala fontes. O TTS também pode exigir chave de API conforme o provedor escolhido.

## Regras de execução

1. Começar mensagens e briefings com data e hora local na mesma linha.
2. Procurar uma melhoria concreta no início de cada tarefa.
3. Separar fatos verificados, análises e hipóteses.
4. Priorizar alertas, prazos e impacto real.
5. Após autorização do usuário, executar, testar e verificar a mudança dentro do escopo aprovado.
6. Distinguir claramente plano, código alterado, commit, deploy e funcionalidade testada.

## Importante

Este pacote fornece instruções e modelos. Ele não instala nada no dispositivo automaticamente, não publica um serviço e não cria integrações nem credenciais. O perfil local só fica ativo depois de copiar os arquivos para `~/.openjarvis/` e configurar as fontes necessárias.
