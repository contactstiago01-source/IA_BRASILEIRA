# Arquitetura da IA Brasileira

## Objetivo
Plataforma experimental modular e independente de fornecedor, preparada para integrar provedores externos e, no futuro, componentes próprios. Integrar APIs externas não significa possuir um modelo fundacional próprio.

## Camadas
- Interface web: não armazena credenciais de provedores.
- API FastAPI: contratos HTTP, validação, CORS e OpenAPI.
- Serviços: regras de conversação e pesquisa.
- Registro de provedores: seleção do adaptador por identificador.
- Adaptadores: autenticação, payload e resposta de cada provedor.
- Configuração: variáveis de ambiente e segredos do servidor.
- Testes: contratos básicos e verificações de saúde.

## Fluxo de conversa
Interface -> API -> validação -> serviço de chat -> registro -> adaptador Gemini/OpenRouter -> resposta normalizada.

## Fluxo de pesquisa
API -> serviço de pesquisa -> Exa -> fontes recuperadas -> provedor escolhido -> resposta com citações e metadados.

## Endpoints
- GET /health: status e indicadores booleanos, sem revelar segredos.
- GET /api/models: provedores e modelos configurados.
- POST /api/chat: conversa.
- POST /api/research: pesquisa e síntese.
- GET /docs: documentação OpenAPI.

## Limitações desta fase
Ainda não há autenticação, contas, banco de dados, persistência de conversas no servidor, limites por usuário, filas, cobrança, observabilidade avançada nem modelos próprios. Não divulgar como serviço pronto para produção. Antes de abrir ao público, implementar autenticação, rate limiting, política de privacidade, monitoramento e testes de segurança.
