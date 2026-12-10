# IA Brasileira

Iniciativa independente de origem brasileira dedicada à pesquisa, ao desenvolvimento e à colaboração em inteligência artificial, com visão internacional e arquitetura tecnológica híbrida.

## Aplicação de teste — versão inicial

O repositório agora contém o primeiro protótipo navegável da interface do **Assistente Inteligente**.

- Interface responsiva de conversação.
- Criação de novas conversas.
- Histórico salvo no armazenamento local do navegador.
- Sugestões de tarefas para testar a experiência.
- Modo de demonstração com respostas simuladas.

> **Limitação importante:** esta versão ainda não utiliza um modelo real de IA, não possui autenticação e não sincroniza conversas entre dispositivos. O histórico fica apenas no navegador utilizado. Não insira dados pessoais ou confidenciais.

## Como testar

1. Abra a página publicada pelo GitHub Pages, quando a publicação estiver habilitada; ou abra o arquivo index.html em um navegador.
2. Clique em **Nova conversa**.
3. Envie uma mensagem ou escolha uma sugestão.
4. Atualize a página para verificar o histórico local.
5. Teste em uma tela de celular e em um computador.

## Próximas etapas

1. Criar backend com API e configuração segura.
2. Integrar um primeiro modelo de IA sem expor chaves no navegador.
3. Implementar cadastro, autenticação e isolamento de dados.
4. Persistir conversas em banco de dados.
5. Criar roteador de modelos, métricas e painel administrativo.
6. Adicionar testes automatizados e documentação da API.

## Direção técnica

A arquitetura de referência prevê uma aplicação modular, com frontend web, backend, camada de integração de modelos, persistência, segurança e observabilidade. As tecnologias finais serão confirmadas por testes de compatibilidade, custo, desempenho e licenciamento.

## Estrutura atual

- index.html — interface.
- style.css — estilos responsivos.
- app.js — interação e armazenamento local.
- docs/STATUS-DO-PROTOTIPO.md — escopo e critérios de validação.

## Segurança e colaboração

Nunca publique tokens, senhas, chaves de API, dados pessoais ou arquivos privados. Antes de contribuir, consulte as políticas de contribuição e segurança do projeto.

**Status:** protótipo de interface em desenvolvimento; ainda não é um serviço de IA pronto para produção.

## Integração com modelos reais — fase experimental

Foi adicionada uma API FastAPI para conectar o chat ao OpenRouter sem expor credenciais no navegador. O primeiro modo usa o roteador gratuito `openrouter/free`, que seleciona um modelo gratuito disponível.

- Backend: `server/main.py`
- Dependências: `requirements.txt`
- Deploy de referência: `render.yaml`
- Configuração pública da URL do backend: `config.js`
- Guia de publicação e testes: [docs/INTEGRACAO-OPENROUTER.md](docs/INTEGRACAO-OPENROUTER.md)

**Atenção:** a integração só responderá com IA real depois que o backend for publicado, a variável secreta `OPENROUTER_API_KEY` for configurada no servidor e a URL pública for informada em `config.js`. Nunca coloque a chave no GitHub. O backend ainda é experimental e não possui autenticação nem proteção contra abuso.
