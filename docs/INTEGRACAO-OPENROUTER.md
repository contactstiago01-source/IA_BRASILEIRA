# Integração OpenRouter — ambiente de testes

## O que foi implementado
- API FastAPI com endpoints /health, /api/models e /api/chat.
- Integração OpenRouter usando o roteador gratuito openrouter/free.
- Chave lida exclusivamente da variável de ambiente OPENROUTER_API_KEY.
- Modos Automático, Rápido, Raciocínio avançado e Programação.
- CORS limitado ao GitHub Pages do projeto e endereços locais.
- Histórico recente enviado ao modelo para manter contexto.

## Publicar o backend no Render
1. Acesse https://render.com/ e conecte sua conta GitHub.
2. Crie um novo Blueprint e selecione este repositório.
3. O Render detectará render.yaml e criará o serviço ia-brasileira-api.
4. No painel do serviço, adicione OPENROUTER_API_KEY como variável secreta. Use uma chave NOVA, criada depois de revogar as chaves expostas.
5. Aguarde o deploy e teste SUA-URL/health. Deve retornar status ok.
6. Copie a URL pública do serviço e informe em config.js na variável window.IA_API_BASE_URL. Faça commit.
7. Abra o GitHub Pages, recarregue e teste uma pergunta.

## Teste local
Instale com pip install -r requirements.txt, defina OPENROUTER_API_KEY no ambiente e execute:
uvicorn server.main:app --reload
A API ficará em http://127.0.0.1:8000.

## Limites e custos
O backend usa openrouter/free, que seleciona um modelo gratuito disponível. Disponibilidade, velocidade e limites dependem do OpenRouter e dos provedores. Consulte https://openrouter.ai/collections/free-models.

## Segurança
- Nunca commitar chaves, tokens ou arquivos .env reais.
- Revogue chaves compartilhadas em chats, capturas de tela ou commits.
- O plano gratuito do Render pode suspender serviços ociosos e ter limites próprios.
- Esta API é experimental: ainda não possui autenticação, quotas por usuário, banco de dados ou proteção contra abuso. Não use dados sensíveis nem disponibilize publicamente sem esses controles.


## Pesquisa na web — Exa + OpenRouter
O modo **Pesquisa na web (Exa + IA)** consulta a Exa Search API e envia os trechos recuperados ao modelo OpenRouter para elaborar uma resposta com referências numeradas.
- Segredo adicional no servidor: EXA_API_KEY.
- Endpoint: POST /api/research.
- O modo de pesquisa exige EXA_API_KEY e OPENROUTER_API_KEY.
- Configure as duas variáveis no painel Render (Environment). Não coloque valores em render.yaml, config.js ou no GitHub.
- Para Blueprint já existente, adicione manualmente EXA_API_KEY no serviço Render; sync: false não solicita novamente segredos em serviços já criados.
- A Exa pode ter limites e custos conforme o plano. Verifique o painel e os preços antes de uso intensivo.
