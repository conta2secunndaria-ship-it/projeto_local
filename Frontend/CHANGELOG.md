# Changelog - Frontend QUALITEC

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

## [2.0.0] - 2025-10-06

### 🎉 Refatoração Completa para Arquitetura Modular

#### ✨ Adicionado

- **Estrutura Modular com ES Modules**
  - `src/main.js` - Orquestrador principal da aplicação
  - `src/config.js` - Configurações centralizadas
  - `src/services/api.js` - Todas as chamadas ao backend
  - `src/utils/validators.js` - Validações (CNPJ, email, etc)
  - `src/utils/helpers.js` - Funções utilitárias (toast, escape HTML, etc)
  - `src/components/ProductCard.js` - Componente de cards de produtos
  - `src/components/Cart.js` - Componente do carrinho
  - `src/components/History.js` - Componente de histórico
  - `src/components/Modal.js` - Componentes de modais

- **Base de Dados Estruturada**
  - `data/products.json` - 23 produtos em 7 categorias
  - Estrutura consistente com campos de filtros por categoria
  - Suporte a filtros dinâmicos baseados em categoria

- **Filtros Dinâmicos por Categoria**
  - Ao selecionar uma categoria, campos específicos aparecem
  - Configurável via `CONFIG.CATEGORY_FILTERS`
  - Suporta busca em campos específicos (part_number, fabricante, etc)

- **Paginação no Catálogo**
  - 12 produtos por página (configurável)
  - Navegação anterior/próxima
  - Indicador de página atual

- **Documentação Completa**
  - `README.md` - Guia de uso e arquitetura
  - `MIGRATION_GUIDE.md` - Guia de migração detalhado
  - `CHANGELOG.md` - Este arquivo
  - Comentários JSDoc em todo código

#### 🔄 Modificado

- **index.html**
  - Migrado para ES Modules (`<script type="module">`)
  - Estrutura HTML limpa e semântica
  - Backup do original em `index-old.html`

- **Gestão de Estado**
  - Estado centralizado em objeto único
  - Persistência em localStorage (cart, user)
  - Separação clara entre estado e UI

- **Filtros de Produtos**
  - Busca textual melhorada (nome, descrição, categoria)
  - Filtros por múltiplas categorias simultaneamente
  - Filtros específicos por categoria (dinâmicos)
  - Debounce em campos de busca (300ms)

- **Tratamento de Erros**
  - Try-catch consistente em operações async
  - Mensagens de erro amigáveis via toast
  - Logging detalhado no console para debug

#### 🔒 Segurança

- **Prevenção de XSS**
  - Função `escapeHTML()` aplicada em todo conteúdo dinâmico
  - Sanitização de filename em downloads
  - Validação de email antes de envio

- **Validação de Inputs**
  - CNPJ validado e formatado automaticamente
  - Email validado com regex
  - Campos obrigatórios verificados antes de submissão

#### 🎨 UI/UX

- Toast notifications com suporte a erro/sucesso
- Modais acessíveis (ESC para fechar, click overlay)
- Contador visual do carrinho sempre atualizado
- Loading states durante operações async (implícito via toast)

#### 📦 Categorias e Produtos

**7 Categorias:**
1. TRANSMISSORES DE PRESSÃO (4 produtos)
2. MANÔMETROS (4 produtos)
3. VÁLVULAS GLOBO (3 produtos)
4. VÁLVULAS CRIOGÊNICAS (2 produtos)
5. REGULADORES (3 produtos)
6. ANEL ORING (3 produtos)
7. PARAFUSOS (4 produtos)

**Total: 23 produtos com especificações completas**

#### 🔧 Configuração

- API_BASE configurável (localhost vs produção)
- Paginação configurável por seção
- Keys de localStorage centralizados
- Timeout de toast configurável
- Mapeamento de filtros por categoria

#### ♻️ Removido

- Dados hard-coded no JavaScript
- Acoplamento direto ao DOM em lógica de negócio
- Código duplicado de fetch/error handling
- Funções globais não organizadas
- Variáveis globais espalhadas

#### 🐛 Corrigido

- CNPJ não era limpo antes de enviar ao backend (agora usa `stripCNPJ`)
- Filtros não resetavam ao limpar (agora limpa estado e UI)
- Paginação não resetava ao filtrar (agora volta para página 1)
- Modal não limpava event listeners (agora usa cloneNode)
- Toast poderia sobrepor mensagens (agora remove classes antes)

---

## [1.0.0] - 2025-10-05

### Versão Inicial (Monolítica)

#### Funcionalidades
- Login via CNPJ e nome
- Catálogo de 8 produtos
- Carrinho de compras
- Geração de PDF
- Envio por email
- Histórico básico

#### Arquitetura
- Arquivo único `app.js` (1154 linhas)
- Dados hard-coded
- Estado global
- DOM manipulation direta

---

## Convenções de Versionamento

Este projeto segue [Semantic Versioning](https://semver.org/):

- **MAJOR** (X.0.0): Mudanças incompatíveis na API
- **MINOR** (x.Y.0): Novas funcionalidades compatíveis
- **PATCH** (x.y.Z): Correções de bugs compatíveis

### Tipos de Mudanças

- `✨ Adicionado` - Novas funcionalidades
- `🔄 Modificado` - Mudanças em funcionalidades existentes
- `🗑️ Depreciado` - Funcionalidades que serão removidas
- `♻️ Removido` - Funcionalidades removidas
- `🐛 Corrigido` - Correções de bugs
- `🔒 Segurança` - Vulnerabilidades corrigidas

---

**Para versões futuras, veja [Próximos Passos](./MIGRATION_GUIDE.md#-próximos-passos)**

