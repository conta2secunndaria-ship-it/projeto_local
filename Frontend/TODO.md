# TODO - Frontend QUALITEC

## ✅ Concluído (v2.0.0)

### Estrutura
- [x] Criar estrutura modular de pastas
- [x] Separar dados em JSON
- [x] Implementar ES Modules
- [x] Backup do código antigo

### Módulos Principais
- [x] config.js - Configurações centralizadas
- [x] main.js - Orquestrador principal
- [x] api.js - Serviço de comunicação com backend
- [x] validators.js - Validações de inputs
- [x] helpers.js - Funções utilitárias

### Componentes
- [x] ProductCard.js - Cards de produtos + paginação
- [x] Cart.js - Carrinho de compras
- [x] History.js - Histórico de propostas
- [x] Modal.js - Modais reutilizáveis

### Dados
- [x] products.json com 23 produtos
- [x] 7 categorias estruturadas
- [x] Campos de filtros por categoria

### Funcionalidades
- [x] Login com CNPJ e nome
- [x] Catálogo com busca textual
- [x] Filtros por categoria
- [x] Filtros dinâmicos por categoria
- [x] Paginação do catálogo
- [x] Carrinho com persistência
- [x] Geração de PDF
- [x] Envio por e-mail
- [x] Histórico com paginação e filtros

### Segurança
- [x] Escape HTML em todo conteúdo dinâmico
- [x] Validação de CNPJ
- [x] Validação de email
- [x] Sanitização de dados antes de enviar

### Documentação
- [x] README.md completo
- [x] MIGRATION_GUIDE.md detalhado
- [x] CHANGELOG.md versionado
- [x] QUICKSTART.md prático
- [x] REFACTORING_SUMMARY.md executivo
- [x] TODO.md (este arquivo)
- [x] Comentários JSDoc no código

---

## 🔜 Próximos Passos

### Alta Prioridade (Próxima Sprint)

#### Testes
- [ ] Setup Jest ou Vitest
- [ ] Testes unitários para validators.js
- [ ] Testes unitários para helpers.js
- [ ] Testes de integração para api.js
- [ ] Testes de componentes

#### Code Quality
- [ ] Setup ESLint
  - [ ] Configurar regras (ES6, imports, etc)
  - [ ] Integrar com VS Code
- [ ] Setup Prettier
  - [ ] Configurar formatação
  - [ ] Pre-commit hook com Husky
- [ ] Adicionar .editorconfig

#### CI/CD
- [ ] GitHub Actions workflow
  - [ ] Lint check
  - [ ] Tests
  - [ ] Build check

### Média Prioridade (1-2 meses)

#### Build System
- [ ] Migrar para Vite
  - [ ] Configurar vite.config.js
  - [ ] Setup dev server com HMR
  - [ ] Configurar build para produção
  - [ ] Otimização de assets
- [ ] Code splitting
- [ ] Tree shaking
- [ ] Minificação

#### TypeScript
- [ ] Instalar TypeScript
- [ ] Configurar tsconfig.json
- [ ] Migrar config.js → config.ts
- [ ] Migrar validators.js → validators.ts
- [ ] Migrar helpers.js → helpers.ts
- [ ] Migrar api.js → api.ts
- [ ] Migrar componentes
- [ ] Migrar main.js → main.ts

#### Performance
- [ ] Lazy loading de componentes
- [ ] Virtual scrolling no catálogo (se necessário)
- [ ] Image lazy loading
- [ ] Service Worker para cache
- [ ] PWA manifest

#### UX Improvements
- [ ] Loading states visuais
- [ ] Skeleton screens
- [ ] Animações de transição
- [ ] Toast melhorado com ícones
- [ ] Confirmação antes de remover do carrinho

### Baixa Prioridade (3+ meses)

#### Advanced Features
- [ ] Comparação de produtos
- [ ] Favoritos persistentes
- [ ] Exportar proposta em Excel
- [ ] Histórico de visualizações
- [ ] Recomendações de produtos

#### Framework Migration
- [ ] Avaliar React vs Vue vs Svelte
- [ ] POC com framework escolhido
- [ ] Migração gradual
- [ ] Setup state management (Redux/Pinia)

#### Testing Avançado
- [ ] E2E tests com Playwright
- [ ] Visual regression tests
- [ ] Performance tests (Lighthouse CI)
- [ ] Accessibility tests (axe-core)

#### Infraestrutura
- [ ] CDN para assets
- [ ] Versionamento de API
- [ ] Feature flags
- [ ] Analytics integration
- [ ] Error tracking (Sentry)

---

## 🐛 Bugs Conhecidos

_Nenhum bug conhecido no momento._

---

## 💡 Ideias Futuras

### Features
- [ ] Modo escuro (dark mode)
- [ ] Multi-idioma (i18n)
- [ ] Chat de suporte
- [ ] Tutorial interativo (onboarding)
- [ ] Atalhos de teclado
- [ ] Busca avançada com Algolia

### Admin Panel
- [ ] CRUD de produtos via UI
- [ ] Upload de imagens de produtos
- [ ] Gestão de categorias
- [ ] Analytics dashboard
- [ ] Gestão de usuários

### Mobile
- [ ] App mobile (React Native)
- [ ] Deep linking
- [ ] Push notifications
- [ ] Offline mode

### Integrações
- [ ] WhatsApp Business API
- [ ] ERP integration
- [ ] Payment gateway
- [ ] CRM integration

---

## 📝 Notas de Desenvolvimento

### Decisões Técnicas

1. **Por que Vanilla JS e não framework?**
   - Projeto atual é pequeno
   - Menos overhead
   - Mais controle
   - Fácil migração futura

2. **Por que ES Modules nativos?**
   - Suporte nativo nos navegadores modernos
   - Não precisa de build para desenvolvimento
   - Preparado para Vite migration

3. **Por que localStorage e não sessionStorage?**
   - Melhor UX (persiste após fechar navegador)
   - Dados não sensíveis
   - Fácil limpar se necessário

### Convenções de Código

1. **Naming:**
   - `camelCase` para funções e variáveis
   - `PascalCase` para componentes (ex: ProductCard)
   - `UPPER_CASE` para constantes em CONFIG

2. **Imports:**
   - Ordem: config → utils → services → components
   - Imports relativos (./...)
   - Named exports preferidos

3. **Comentários:**
   - JSDoc para funções públicas
   - Comentários inline para lógica complexa
   - TODO/FIXME para itens pendentes

4. **Tratamento de Erros:**
   - Try-catch em todas operações async
   - Toast para erros de usuário
   - Console.error para debug

---

## 🔗 Links Úteis

### Documentação do Projeto
- [README.md](./README.md)
- [QUICKSTART.md](./QUICKSTART.md)
- [MIGRATION_GUIDE.md](./MIGRATION_GUIDE.md)
- [REFACTORING_SUMMARY.md](./REFACTORING_SUMMARY.md)

### Recursos Externos
- [ES Modules MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules)
- [Vite Documentation](https://vitejs.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Jest Documentation](https://jestjs.io/)
- [Playwright Documentation](https://playwright.dev/)

---

**Última atualização:** Outubro 6, 2025  
**Próxima revisão:** Após implementação de testes unitários

