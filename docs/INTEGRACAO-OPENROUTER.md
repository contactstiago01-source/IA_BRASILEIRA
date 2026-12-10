# Provedores de IA — IA Brasileira

## Integração disponível
O backend FastAPI oferece seleção de provedor por solicitação:
- **Google Gemini** (padrão da interface): usa a Gemini Developer API pelo endpoint generateContent.
- **OpenRouter**: usa o roteador openrouter/free como alternativa.
- **Pesquisa na web**: consulta Exa Search e envia os trechos recuperados ao provedor selecionado para síntese com referências.

## Variáveis secretas do backend
Cadastre no painel do serviço de hospedagem, nunca no GitHub:
- `GOOGLE_API_KEY`: chave nova do Google AI Studio.
- `OPENROUTER_API_KEY`: chave OpenRouter nova.
- `EXA_API_KEY`: chave Exa para pesquisa web.

Se uma chave já foi compartilhada em conversa, captura de tela ou commit, revogue-a e gere outra antes de cadastrar. Não cole segredos em Issues, README, arquivos .js ou YAML.

## Publicar no Render
1. Conecte o repositório `contactstiago01-source/IA_BRASILEIRA` ao Render como Blueprint.
2. O arquivo `render.yaml` declara o serviço `ia-brasileira-api` e solicita as três variáveis secretas.
3. Cadastre os valores das chaves novas na área Environment do serviço.
4. Aguarde o deploy e abra `https://SUA-URL/health`. O retorno deve indicar quais provedores estão configurados, sem revelar as chaves.
5. Copie a URL real do serviço e configure `window.IA_API_BASE_URL` em `config.js` (sem barra final).

## Testes
- Selecione Google Gemini e envie uma pergunta simples.
- Selecione OpenRouter e repita a pergunta.
- Selecione Pesquisa na web (Exa + IA) para pesquisar com o provedor selecionado.

## Segurança e limitações
As chaves são lidas apenas de variáveis de ambiente do servidor. Não coloque chaves no frontend. O projeto ainda é experimental e não possui autenticação, quotas por usuário ou proteção contra abuso; monitore custos e limites e não envie dados sensíveis. O GitHub Pages hospeda apenas o frontend; a API precisa estar publicada separadamente.
