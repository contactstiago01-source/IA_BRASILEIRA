# Estado do protótipo

## Entrega inicial

- [x] Interface web responsiva.
- [x] Envio de mensagens em modo de demonstração.
- [x] Criação e navegação entre conversas.
- [x] Histórico local no navegador.
- [x] Aviso visível de que as respostas são simuladas.
- [ ] Backend/API.
- [ ] Integração com modelo real.
- [ ] Cadastro e autenticação.
- [ ] Banco de dados e histórico por usuário.
- [ ] Métricas, testes automatizados e painel administrativo.

## Como validar esta versão

1. Abrir a página em navegador desktop.
2. Enviar mensagens e testar as sugestões.
3. Criar mais de uma conversa e alternar entre elas.
4. Recarregar a página e conferir a persistência local.
5. Repetir os testes em dispositivo móvel.

## Limitações conhecidas

Esta versão é somente um protótipo de interface. As respostas são exemplos determinísticos no próprio navegador. O armazenamento local não equivale a um banco de dados e não oferece autenticação, sincronização, isolamento de usuários ou proteção adequada para dados sensíveis.

## Próxima entrega técnica

Implementar uma API de backend e uma camada de integração de modelos. As chaves de provedores deverão permanecer no servidor, em variáveis de ambiente ou serviço de segredos. Antes de habilitar testes públicos com usuários, adicionar autenticação, limites de uso, política de privacidade, tratamento de erros e testes de segurança.