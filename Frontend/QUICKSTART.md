# 🚀 Quick Start - Frontend QUALITEC

Guia rápido para começar a usar o novo frontend modular.

## ⚡ Início Rápido (2 minutos)

### 1. Inicie o Backend

```bash
cd "C:\Users\Vendas2\Desktop\projeto 5.1"
docker-compose up -d
```

### 2. Acesse o Frontend

Abra no navegador: **http://localhost:8080**

### 3. Faça Login

- **CNPJ:** `09.117.117/0001-24` (ou qualquer CNPJ de 14 dígitos)
- **Nome:** Seu nome

### 4. Explore!

✅ **Catálogo** - 23 produtos em 7 categorias  
✅ **Filtros** - Busca + filtros por categoria + filtros dinâmicos  
✅ **Carrinho** - Adicione produtos  
✅ **Proposta** - Gere PDF ou envie por email  
✅ **Histórico** - Veja propostas anteriores

## 📂 Estrutura Visual

```
Frontend/
│
├── 📄 index.html              ← Página principal (ES Modules)
├── 🎨 style.css               ← Estilos globais
├── 🖼️ logo.png                ← Logo QUALITEC
│
├── 📁 data/
│   └── products.json          ← 23 produtos estruturados
│
├── 📁 src/
│   ├── main.js                ← ⭐ Orquestrador principal
│   ├── config.js              ← Configurações
│   │
│   ├── 📁 services/
│   │   └── api.js             ← Chamadas ao backend
│   │
│   ├── 📁 utils/
│   │   ├── validators.js      ← Validações (CNPJ, email)
│   │   └── helpers.js         ← Utilitários (toast, escape)
│   │
│   └── 📁 components/
│       ├── ProductCard.js     ← Cards de produtos
│       ├── Cart.js            ← Carrinho
│       ├── History.js         ← Histórico
│       └── Modal.js           ← Modais
│
└── 📁 docs/
    ├── README.md              ← Documentação completa
    ├── MIGRATION_GUIDE.md     ← Guia de migração
    ├── CHANGELOG.md           ← Histórico de mudanças
    └── QUICKSTART.md          ← Este arquivo
```

## 🎯 Casos de Uso Comuns

### Adicionar Novo Produto

**1. Edite `data/products.json`:**

```json
{
  "id": "NOVO-001",
  "name": "Meu Novo Produto",
  "category": "MANÔMETROS",
  "manufacturer": "Fabricante XYZ",
  "price": 999.00,
  "image": "https://via.placeholder.com/300x200",
  "description": "Descrição completa do produto",
  "filters": {
    "part_number": "MNP-001",
    "fabricante": "XYZ",
    "diametro_nominal": "100mm",
    "faixa_trabalho": "0 a 16 bar"
  }
}
```

**2. Recarregue a página** - Pronto! ✅

### Mudar URL da API

**Edite `src/config.js`:**

```javascript
export const CONFIG = {
  API_BASE: 'https://api.meudominio.com',
  // ...
};
```

### Ajustar Paginação

**Edite `src/config.js`:**

```javascript
export const CONFIG = {
  PRODUCTS_PER_PAGE: 24,  // Era 12
  HISTORY_PER_PAGE: 20,   // Era 10
  // ...
};
```

### Adicionar Nova Categoria com Filtros

**1. Adicione produtos em `data/products.json`:**

```json
{
  "id": "CAT-001",
  "category": "MINHA NOVA CATEGORIA",
  "filters": {
    "campo1": "valor1",
    "campo2": "valor2"
  }
}
```

**2. Configure filtros em `src/config.js`:**

```javascript
CATEGORY_FILTERS: {
  'MINHA NOVA CATEGORIA': [
    'campo1', 'campo2'
  ]
}
```

**3. Pronto!** Filtros dinâmicos funcionam automaticamente. ✅

## 🔍 Debug

### Console do Navegador

**F12** → Console

```javascript
// Ver estado do carrinho
console.log(localStorage.getItem('qualitec_cart'));

// Ver usuário atual
console.log(localStorage.getItem('qualitec_current_user'));

// Limpar localStorage
localStorage.clear();
```

### Verificar Endpoints da API

```bash
# Status do backend
curl http://localhost:5000/health

# Testar login
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{"cnpj":"09117117000124","nome":"Teste"}'

# Ver histórico
curl "http://localhost:5000/api/history?cnpj=09117117000124&limit=10"
```

### Logs do Backend

```bash
# Logs do container backend
docker logs qualitec-backend -f

# Logs do worker Celery
docker logs qualitec-worker -f
```

## 📱 Testar em Dispositivos

### Desktop
- Chrome 61+ ✅
- Firefox 60+ ✅
- Safari 11+ ✅
- Edge 16+ ✅

### Mobile
- iOS Safari 11+ ✅
- Chrome Android 61+ ✅

### Teste Responsivo

**F12** → Toggle Device Toolbar (Ctrl+Shift+M)

Testar em:
- Mobile S (320px)
- Mobile L (425px)
- Tablet (768px)
- Desktop (1024px+)

## 🛠️ Desenvolvimento

### Modificar Componente

**Exemplo: Adicionar campo no ProductCard**

```javascript
// src/components/ProductCard.js

export function renderProductCard(product, onViewDetails, onAddToCart) {
  const card = document.createElement('div');
  card.innerHTML = `
    <div class="product-card">
      <!-- ... código existente ... -->
      
      <!-- ⭐ NOVO CAMPO -->
      <span class="product-manufacturer">
        ${escapeHTML(product.manufacturer)}
      </span>
    </div>
  `;
  return card;
}
```

**Nenhuma mudança em outros arquivos necessária!** ✅

### Adicionar Nova Validação

```javascript
// src/utils/validators.js

/**
 * Valida CEP brasileiro
 */
export function validateCEP(cep) {
  const cleaned = cep.replace(/\D/g, '');
  return cleaned.length === 8;
}

/**
 * Formata CEP: 00000-000
 */
export function formatCEP(cep) {
  return cep
    .replace(/\D/g, '')
    .replace(/(\d{5})(\d)/, '$1-$2')
    .replace(/(-\d{3})\d+?$/, '$1');
}
```

**Use em qualquer lugar:**

```javascript
import { validateCEP, formatCEP } from './utils/validators.js';
```

### Criar Nova Função Helper

```javascript
// src/utils/helpers.js

/**
 * Formata telefone: (11) 3902-3032
 */
export function formatPhone(phone) {
  const cleaned = phone.replace(/\D/g, '');
  return cleaned
    .replace(/^(\d{2})(\d)/g, '($1) $2')
    .replace(/(\d{4})(\d)/, '$1-$2');
}
```

## 📊 Métricas do Código

```bash
# Contar linhas de código
find Frontend/src -name "*.js" -exec wc -l {} +

# Resultado esperado:
# ~600 linhas main.js
# ~180 linhas api.js
# ~150 linhas helpers.js
# ~120 linhas ProductCard.js
# ~110 linhas Modal.js
# ~100 linhas History.js
# ~90 linhas Cart.js
# ~60 linhas validators.js
# ~50 linhas config.js
# ---------------------
# TOTAL: ~1460 linhas (vs 1154 no monólito)
# Mas com MUITO mais funcionalidades!
```

## 🎓 Próximos Passos

1. **Leia a documentação completa:** [README.md](./README.md)
2. **Entenda a migração:** [MIGRATION_GUIDE.md](./MIGRATION_GUIDE.md)
3. **Veja o que mudou:** [CHANGELOG.md](./CHANGELOG.md)

## 🆘 Problemas Comuns

### Erro: "Cannot use import statement"

❌ **Problema:** Navegador antigo ou script sem `type="module"`

✅ **Solução:**
- Use navegador moderno (Chrome 61+)
- Verifique se `index.html` tem: `<script type="module" src="./src/main.js"></script>`

### Erro: "Failed to fetch"

❌ **Problema:** Backend não está rodando

✅ **Solução:**
```bash
docker-compose ps  # Verificar status
docker-compose up -d  # Iniciar se parado
```

### Produtos não aparecem

❌ **Problema:** JSON inválido

✅ **Solução:**
1. Valide JSON em: https://jsonlint.com/
2. Verifique console do navegador (F12)
3. Teste endpoint: `curl http://localhost:8080/data/products.json`

### Filtros dinâmicos não funcionam

❌ **Problema:** Nome de categoria incompatível

✅ **Solução:**
- Em `products.json`: `"category": "MANÔMETROS"`
- Em `config.js`: `'MANÔMETROS': [...]`
- Devem ser **exatamente iguais** (maiúsculas, acentos, etc)

## 💡 Dicas Pro

### Atalhos de Teclado

- **F5** - Recarregar página
- **Ctrl+Shift+R** - Recarregar ignorando cache
- **F12** - Abrir DevTools
- **Ctrl+Shift+M** - Toggle device toolbar

### Chrome DevTools

1. **Network tab** - Ver todas as requisições
2. **Console tab** - Ver logs e erros
3. **Application tab** → Local Storage - Ver dados salvos
4. **Sources tab** - Debug JavaScript

### VS Code Extensions Recomendadas

- **ESLint** - Lint JavaScript
- **Prettier** - Formatação automática
- **Path Intellisense** - Autocomplete de caminhos
- **Import Cost** - Ver tamanho dos imports

## 🎉 Pronto!

Você já sabe o suficiente para começar!

**Bom desenvolvimento! 🚀**

---

**Dúvidas?** Leia [README.md](./README.md) ou [MIGRATION_GUIDE.md](./MIGRATION_GUIDE.md)

