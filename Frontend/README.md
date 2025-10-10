# QUALITEC Frontend - Arquitetura Modular

## 📁 Estrutura do Projeto

```
Frontend/
├── index.html                    # Página principal (ES Modules)
├── style.css                     # Estilos globais
├── logo.png                      # Logo da empresa
├── data/
│   └── products.json            # Base de dados de produtos (23 produtos)
├── src/
│   ├── main.js                  # Orquestrador principal da aplicação
│   ├── config.js                # Configurações centralizadas
│   ├── services/
│   │   └── api.js              # Todas as chamadas à API backend
│   ├── utils/
│   │   ├── validators.js       # Validação de dados (CNPJ, email, etc)
│   │   └── helpers.js          # Funções utilitárias (escape HTML, toast, etc)
│   └── components/
│       ├── ProductCard.js      # Renderização de cards de produtos
│       ├── Cart.js             # Gestão do carrinho
│       ├── History.js          # Histórico de propostas
│       └── Modal.js            # Modais (detalhes, confirmação email)
└── README.md                    # Este arquivo
```

## 🚀 Funcionalidades

### ✅ Implementadas

1. **Autenticação**
   - Login via CNPJ e nome
   - Validação e formatação automática de CNPJ
   - Persistência em localStorage

2. **Catálogo de Produtos**
   - 23 produtos distribuídos em 7 categorias
   - Busca textual por nome, descrição e categoria
   - Filtros por categoria (múltipla seleção)
   - **Filtros dinâmicos por categoria** (campos específicos aparecem ao selecionar uma categoria)
   - Paginação (12 produtos por página, configurável)
   - Ordenação alfabética

3. **Carrinho de Compras**
   - Adicionar/remover produtos
   - Persistência em localStorage
   - Contador visual no header
   - Visualização detalhada dos itens

4. **Geração de Propostas**
   - Download de PDF via backend
   - Envio por e-mail
   - Nome customizável para proposta
   - Salvamento automático no histórico

5. **Histórico**
   - Listagem de propostas anteriores
   - Filtros por ação (download/email), data e busca textual
   - Paginação (10 itens por página)
   - Re-download de PDFs anteriores
   - Sincronização com backend

6. **UI/UX**
   - Toast notifications
   - Modais para detalhes de produtos
   - Confirmação de e-mail antes de envio
   - Design responsivo
   - Escape de HTML para prevenir XSS

## 🔧 Configuração

### API Base URL

Configure em `src/config.js`:

```javascript
API_BASE: window.location.hostname === 'localhost' 
  ? 'http://localhost:5000'
  : '/api'
```

### Paginação

Ajuste em `src/config.js`:

```javascript
PRODUCTS_PER_PAGE: 12,
HISTORY_PER_PAGE: 10
```

### Categorias e Filtros Dinâmicos

Os filtros específicos de cada categoria são definidos em `src/config.js` no objeto `CATEGORY_FILTERS`:

```javascript
CATEGORY_FILTERS: {
  'TRANSMISSORES DE PRESSÃO': [
    'part_number', 'fabricante', 'tipo_medicao', 'sinal_saida',
    'faixa_trabalho', 'material_diafragma', 'conexao_processo', 'display'
  ],
  'MANÔMETROS': [...],
  // ...
}
```

## 📦 Produtos

### Categorias Disponíveis

1. **TRANSMISSORES DE PRESSÃO** (4 produtos)
   - Filtros: part_number, fabricante, tipo_medicao, sinal_saida, faixa_trabalho, material_diafragma, conexao_processo, display

2. **MANÔMETROS** (4 produtos)
   - Filtros: part_number, fabricante, tipo_medicao, diametro_nominal, posicao_montagem, conexao_instrumento, material_invocorpo, classe_exatidao, faixa_trabalho, enchimento_glicerina

3. **VÁLVULAS GLOBO** (3 produtos)
   - Filtros: vias, tipo_construcao, classe_pressao, diametro_nominal, tipo_conexoes, material_corpo, tipo_atuador, posicionador

4. **VÁLVULAS CRIOGÊNICAS** (2 produtos)
   - Filtros: vias, tipo_construcao, classe_pressao, diametro_nominal, tipo_conexoes, material_corpo, tipo_assento

5. **REGULADORES** (3 produtos)
   - Sem filtros específicos

6. **ANEL ORING** (3 produtos)
   - Filtros: diametro_interno, secao, material

7. **PARAFUSOS** (4 produtos)
   - Filtros: cabeca, comprimento, rosca, material, diametro

### Estrutura de Produto

```json
{
  "id": "TP-3051",
  "name": "TP-3051 Transmissor de Pressão Diferencial",
  "category": "TRANSMISSORES DE PRESSÃO",
  "manufacturer": "Rosemount",
  "price": 2890.00,
  "image": "URL_da_imagem",
  "description": "Descrição do produto",
  "filters": {
    "part_number": "TP-3051CD",
    "fabricante": "Rosemount",
    "tipo_medicao": "Pressão Diferencial",
    // ... campos específicos da categoria
  }
}
```

## 🔌 API Endpoints Utilizados

### Autenticação
- `POST /api/users` - Cria/atualiza usuário

### Histórico
- `POST /api/history` - Salva proposta no histórico
- `GET /api/history?cnpj=...&limit=...&offset=...` - Lista histórico com paginação
- `GET /api/history/:id` - Obtém item específico do histórico

### Propostas
- `POST /api/proposal/pdf/sync` - Gera PDF sincronamente (retorna Blob)
- `POST /api/proposal/email` - Envia proposta por e-mail

## 🎨 Componentes

### ProductCard
Renderiza cards individuais de produtos com botões de ação.

```javascript
import { renderProductGrid, renderPagination } from './components/ProductCard.js';

renderProductGrid(products, container, onViewDetails, onAddToCart, pagination);
```

### Cart
Gerencia visualização e ações do carrinho.

```javascript
import { renderCart, updateCartCount } from './components/Cart.js';

renderCart(cartItems, container, onRemove);
updateCartCount(count);
```

### History
Exibe histórico com paginação e filtros.

```javascript
import { renderHistory, renderHistoryPagination } from './components/History.js';

renderHistory(items, container, onRedownload);
renderHistoryPagination(paginationInfo, container, onPageChange);
```

### Modal
Modais reutilizáveis para detalhes e confirmações.

```javascript
import { showProductModal, showEmailModal, closeModal } from './components/Modal.js';

showProductModal(product, onAddToCart);
showEmailModal(onConfirm);
closeModal('modalId');
```

## 🔐 Segurança

- **XSS Prevention**: Todas as strings são escapadas via `escapeHTML()`
- **Input Validation**: CNPJ e email validados antes de envio
- **LocalStorage**: Apenas dados não sensíveis (cart, user info básica)
- **API Sanitization**: CNPJ limpo de formatação antes de envio ao backend

## 📱 Responsividade

O design é responsivo e funciona em:
- Desktop (≥1024px)
- Tablet (768px - 1023px)
- Mobile (≤767px)

## 🚀 Próximos Passos Sugeridos

1. **Build System**: Migrar para Vite ou Webpack para bundling
2. **TypeScript**: Adicionar tipagem estática
3. **Tests**: Implementar testes unitários (Jest/Vitest)
4. **PWA**: Adicionar Service Worker para offline support
5. **Analytics**: Integrar tracking de eventos
6. **Imagens**: Substituir placeholders por imagens reais dos produtos

## 🐛 Debug

Para debug, abra o console do navegador:

```javascript
// Acessar estado global (apenas em dev)
console.log('User:', localStorage.getItem('qualitec_current_user'));
console.log('Cart:', localStorage.getItem('qualitec_cart'));
```

## 📄 Licença

Proprietário - QUALITEC Comercio e Servicos de Instrumentos de Medicao LTDA

---

**Desenvolvido com ES6+ Modules, Vanilla JavaScript e arquitetura modular.**

