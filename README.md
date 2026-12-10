# IA Brasileira

Iniciativa independente de origem brasileira dedicada à pesquisa, ao desenvolvimento e à colaboração em inteligência artificial, com visão internacional.

## Estado atual
O repositório contém uma interface web experimental e um backend FastAPI modular. A API possui adaptadores para Google Gemini e OpenRouter e um fluxo de pesquisa com Exa. **A publicação e o teste ponta a ponta do backend ainda dependem da configuração do ambiente de hospedagem e das chaves secretas.**

## Arquitetura
- `server/api`: rotas HTTP.
- `server/schemas`: contratos e validação.
- `server/services`: orquestração dos casos de uso.
- `server/providers`: adaptadores Gemini/OpenRouter e registro.
- `server/core`: configuração central.
- `tests`: testes automatizados.
- `docs/ARQUITETURA.md`: desenho técnico.
- `docs/ROADMAP.md`: etapas futuras.

## Executar localmente
1. Python 3.11 ou superior.
2. Crie um ambiente virtual e instale `pip install -r requirements.txt`.
3. Configure variáveis de ambiente com base em `.env.example`. Nunca comite valores reais.
4. Execute `uvicorn server.main:app --reload`.
5. Abra `http://127.0.0.1:8000/docs`.
6. Rode `pytest`.

## Variáveis secretas
- `GOOGLE_API_KEY`
- `OPENROUTER_API_KEY`
- `EXA_API_KEY`

No Render, cadastre os valores na área Environment. Não coloque segredos no frontend, README, YAML ou commits.

## Publicação
O arquivo `render.yaml` descreve o serviço de API. GitHub Pages hospeda somente o frontend; não executa Python. Depois de publicar a API, configure a URL pública em `config.js`.

## Segurança e limitações
Esta versão ainda não possui autenticação, banco de dados, persistência central de conversas, rate limiting nem proteção contra abuso. Não use dados sensíveis e não apresente o protótipo como serviço pronto para produção. Revogue chaves que já tenham sido expostas e cadastre somente chaves novas no servidor.

## Direção do projeto
O objetivo de longo prazo inclui avaliar modelos abertos, desenvolver componentes próprios e publicar pesquisa reproduzível. Integrações com provedores externos são infraestrutura de experimentação, não modelos próprios.
