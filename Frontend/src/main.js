/**
 * Main Application Entry Point
 * Orchestrates all application components and state
 */

import { CONFIG } from './config.js';
import { validateCNPJ, validateEmail, validateRequired, formatCNPJ, stripCNPJ } from './utils/validators.js';
import {
  showToast,
  escapeHTML,
  persistToLocalStorage,
  getFromLocalStorage,
  removeFromLocalStorage,
  downloadBlob,
  sanitizeFilename,
  debounce,
  formatFilterLabel
} from './utils/helpers.js';
import {
  createUser,
  saveProposal,
  getHistory,
  getHistoryItem,
  generatePdf,
  sendProposalEmail
} from './services/api.js';
import { renderProductGrid, renderPagination } from './components/ProductCard.js';
import { renderCart, updateCartCount, calculateCartTotals } from './components/Cart.js';
import { renderHistory, renderHistoryPagination, setupHistoryFilters } from './components/History.js';
import { showProductModal, showEmailModal, closeModal, setupModals } from './components/Modal.js';

// ========================================
// Application State
// ========================================

const state = {
  currentUser: null,
  cart: [],
  products: [],
  filteredProducts: [],
  currentPage: 1,
  filters: {
    search: '',
    categories: [],
    dynamicFilters: {}
  },
  history: {
    items: [],
    pagination: {
      limit: CONFIG.HISTORY_PER_PAGE,
      offset: 0,
      total: 0
    },
    filters: {
      q: '',
      acao: '',
      from: '',
      to: ''
    }
  }
};

// ========================================
// Data Loading
// ========================================

/**
 * Loads products from JSON file
 */
async function loadProducts() {
  try {
    const response = await fetch('./data/products.json');
    const data = await response.json();
    state.products = data.products || [];
    state.filteredProducts = [...state.products];
    return data;
  } catch (error) {
    console.error('Error loading products:', error);
    showToast('Erro ao carregar produtos', true);
    return null;
  }
}

// ========================================
// State Management
// ========================================

/**
 * Loads state from localStorage
 */
function loadState() {
  const savedUser = getFromLocalStorage(CONFIG.STORAGE_KEYS.CURRENT_USER);
  const savedCart = getFromLocalStorage(CONFIG.STORAGE_KEYS.CART);
  
  if (savedUser) {
    state.currentUser = savedUser;
  }
  
  if (savedCart && Array.isArray(savedCart)) {
    state.cart = savedCart;
  }
}

/**
 * Saves user to state and localStorage
 */
function setCurrentUser(user) {
  state.currentUser = user;
  persistToLocalStorage(CONFIG.STORAGE_KEYS.CURRENT_USER, user);
}

/**
 * Clears user from state and localStorage
 */
function clearCurrentUser() {
  state.currentUser = null;
  removeFromLocalStorage(CONFIG.STORAGE_KEYS.CURRENT_USER);
}

/**
 * Saves cart to localStorage
 */
function persistCart() {
  persistToLocalStorage(CONFIG.STORAGE_KEYS.CART, state.cart);
}

// ========================================
// Navigation
// ========================================

/**
 * Shows a specific section and hides others
 */
function showSection(sectionId) {
  const sections = ['loginSection', 'catalogSection', 'cartSection', 'historySection'];
  sections.forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.classList.toggle('hidden', id !== sectionId);
    }
  });
  
  if (sectionId === 'historySection') {
    loadHistoryData();
  }
}

/**
 * Updates user info display
 */
function updateUserInfo() {
  const userInfo = document.getElementById('userInfo');
  const userName = document.getElementById('userName');
  const userCnpj = document.getElementById('userCnpj');
  const headerNav = document.querySelector('.header__nav');
  
  if (state.currentUser) {
    if (userName) userName.textContent = state.currentUser.nome;
    if (userCnpj) userCnpj.textContent = formatCNPJ(state.currentUser.cnpj);
    if (userInfo) userInfo.style.display = 'flex';
    if (headerNav) headerNav.style.display = 'flex';
  } else {
    if (userInfo) userInfo.style.display = 'none';
    if (headerNav) headerNav.style.display = 'none';
  }
}

// ========================================
// Login/Logout
// ========================================

/**
 * Handles user login
 */
async function login(cnpj, nome) {
  try {
    const user = { cnpj: stripCNPJ(cnpj), nome: nome.trim() };
    setCurrentUser(user);
    
    // Authenticate with backend to get JWT token
    try {
      await createUser(cnpj, nome);
      console.log('✅ Authentication successful');
    } catch (err) {
      console.warn('⚠️ Backend authentication failed, continuing with local user:', err);
    }
    
    updateUserInfo();
    showSection('catalogSection');
    showToast(`Bem-vindo, ${nome}!`);
    
    // Initialize catalog
    await renderCatalog();
  } catch (error) {
    console.error('Login error:', error);
    showToast('Erro ao fazer login', true);
  }
}

/**
 * Handles user logout
 */
function logout() {
  clearCurrentUser();
  state.cart = [];
  persistCart();
  updateUserInfo();
  updateCartCount(0);
  showSection('loginSection');
  showToast('Logout realizado com sucesso!');
}

// ========================================
// Product Catalog
// ========================================

/**
 * Applies filters to products
 */
function applyFilters() {
  let filtered = [...state.products];
  
  // Text search
  if (state.filters.search) {
    const searchLower = state.filters.search.toLowerCase();
    filtered = filtered.filter(p =>
      p.name.toLowerCase().includes(searchLower) ||
      p.description?.toLowerCase().includes(searchLower) ||
      p.category.toLowerCase().includes(searchLower)
    );
  }
  
  // Category filter (single selection)
  if (state.filters.categories.length > 0) {
    filtered = filtered.filter(p =>
      state.filters.categories.includes(p.category)
    );
  }
  
  // Dynamic filters (based on selected category)
  Object.entries(state.filters.dynamicFilters).forEach(([key, values]) => {
    if (key === 'part_number') return; // Exclude part_number
    
    if (Array.isArray(values) && values.length > 0) {
      // Multiple values: product must match at least one
      filtered = filtered.filter(p =>
        p.filters && p.filters[key] && 
        values.some(v => String(p.filters[key]) === String(v))
      );
    } else if (values) {
      // Single value (legacy support)
      filtered = filtered.filter(p =>
        p.filters && p.filters[key] && 
        String(p.filters[key]) === String(values)
      );
    }
  });
  
  state.filteredProducts = filtered;
  state.currentPage = 1;
  
  // Update available filter values
  updateAvailableFilterValues(filtered);
  
  // Auto-fill filters if only 1 product remains (without re-applying filters)
  if (filtered.length === 1) {
    autoFillFiltersForSingleProduct(filtered[0]);
  }
  
  renderCatalog();
}

/**
 * Renders product catalog with pagination
 */
async function renderCatalog() {
  const container = document.getElementById('productsGrid');
  const paginationContainer = document.createElement('div');
  paginationContainer.className = 'pagination-container';
  
  const productsContent = document.querySelector('.products-content');
  if (productsContent) {
    const existingPagination = productsContent.querySelector('.pagination-container');
    if (existingPagination) {
      existingPagination.remove();
    }
  }
  
  renderProductGrid(
    state.filteredProducts,
    container,
    handleViewDetails,
    handleAddToCart,
    {
      current: state.currentPage,
      perPage: CONFIG.PRODUCTS_PER_PAGE,
      total: state.filteredProducts.length
    }
  );
  
  renderPagination(
    state.filteredProducts.length,
    CONFIG.PRODUCTS_PER_PAGE,
    state.currentPage,
    paginationContainer,
    (newPage) => {
      state.currentPage = newPage;
      renderCatalog();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  );
  
  if (productsContent) {
    productsContent.appendChild(paginationContainer);
  }
}

/**
 * Sets up catalog filters
 */
function setupCatalogFilters() {
  const searchInput = document.getElementById('searchInput');
  const clearFiltersBtn = document.getElementById('clearFilters');
  const categoryFiltersContainer = document.getElementById('categoryFilters');
  
  // Search input with debounce
  if (searchInput) {
    const debouncedSearch = debounce(() => {
      state.filters.search = searchInput.value;
      applyFilters();
    }, 250);
    searchInput.addEventListener('input', debouncedSearch);
  }
  
  // Category checkboxes (single selection behavior)
  if (categoryFiltersContainer) {
    const categories = [...new Set(state.products.map(p => p.category))];
    categoryFiltersContainer.innerHTML = categories.map(cat => `
      <div class="filter-checkbox">
        <input type="checkbox" id="cat-${escapeHTML(cat)}" value="${escapeHTML(cat)}" data-category>
        <label for="cat-${escapeHTML(cat)}">${escapeHTML(cat)}</label>
      </div>
    `).join('');
    
    categoryFiltersContainer.addEventListener('change', (e) => {
      if (e.target.type === 'checkbox' && e.target.dataset.category !== undefined) {
        const clickedCheckbox = e.target;
        const allCheckboxes = categoryFiltersContainer.querySelectorAll('input[data-category]');
        
        // Single selection: uncheck all others
        allCheckboxes.forEach(cb => {
          if (cb !== clickedCheckbox) {
            cb.checked = false;
          }
        });
        
        // Update state
        state.filters.categories = clickedCheckbox.checked ? [clickedCheckbox.value] : [];
        
        // Update dynamic filters based on selected category
        updateDynamicFilters();
        applyFilters();
      }
    });
  }
  
  // Clear filters
  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener('click', () => {
      state.filters = { search: '', categories: [], dynamicFilters: {} };
      if (searchInput) searchInput.value = '';
      categoryFiltersContainer?.querySelectorAll('input').forEach(cb => cb.checked = false);
      clearDynamicFilters();
      updateAvailableFilterValues(state.products);
      applyFilters();
    });
  }
}

/**
 * Updates dynamic filters based on selected categories
 */
function updateDynamicFilters() {
  const dynamicFiltersContainer = document.getElementById('dynamicFilters');
  if (!dynamicFiltersContainer) return;
  
  if (state.filters.categories.length !== 1) {
    dynamicFiltersContainer.innerHTML = '<p class="filter-hint">Selecione uma categoria para ver filtros específicos</p>';
    return;
  }
  
  const selectedCategory = state.filters.categories[0];
  const filterFields = (CONFIG.CATEGORY_FILTERS[selectedCategory] || [])
    .filter(field => field !== 'part_number'); // Exclude part_number
  
  if (filterFields.length === 0) {
    dynamicFiltersContainer.innerHTML = '<p class="filter-hint">Nenhum filtro específico disponível</p>';
    return;
  }
  
  // Group filters by logical sections
  const filterGroups = groupFiltersBySection(filterFields);
  
  dynamicFiltersContainer.innerHTML = `
    <div class="filter-group">
      <h4>Filtros Específicos</h4>
      ${Object.entries(filterGroups).map(([groupName, fields]) => `
        <div class="collapsible-filter-section">
          <button 
            type="button"
            class="collapsible-header" 
            data-group="${escapeHTML(groupName)}"
            aria-expanded="false"
            tabindex="0"
          >
            <span class="chevron">▶</span>
            <span class="group-title">${escapeHTML(groupName)}</span>
            <span class="active-count" data-group-count="${escapeHTML(groupName)}"></span>
          </button>
          <div class="collapsible-content" data-content="${escapeHTML(groupName)}">
            ${fields.map(field => {
              const availableValues = getAvailableFilterValues(field, state.filteredProducts);
              const selectedValues = state.filters.dynamicFilters[field] || [];
              
              return `
                <div class="filter-field-group" data-field-container="${escapeHTML(field)}">
                  <h5 class="filter-field-title">${formatFilterLabel(field)}</h5>
                  <div class="checkbox-list">
                    ${availableValues.length === 0 
                      ? '<p class="no-options">Nenhuma opção disponível</p>'
                      : availableValues.map(value => {
                          const isChecked = Array.isArray(selectedValues) 
                            ? selectedValues.includes(value)
                            : selectedValues === value;
                          
                          return `
                            <div class="filter-checkbox">
          <input 
                                type="checkbox" 
                                id="filter-${escapeHTML(field)}-${escapeHTML(value)}"
                                value="${escapeHTML(value)}"
            data-filter="${escapeHTML(field)}"
                                ${isChecked ? 'checked' : ''}
                              >
                              <label for="filter-${escapeHTML(field)}-${escapeHTML(value)}">
                                ${escapeHTML(value)}
                              </label>
                            </div>
                          `;
                        }).join('')
                    }
                  </div>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      `).join('')}
    </div>
  `;
  
  // Setup collapsible behavior
  setupCollapsibleFilters(dynamicFiltersContainer);
  
  // Add event listeners to checkboxes
  dynamicFiltersContainer.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
    checkbox.addEventListener('change', handleFilterCheckboxChange);
  });
  
  // Update available values
  updateAvailableFilterValues(state.filteredProducts);
}

/**
 * Groups filter fields by logical sections
 */
function groupFiltersBySection(fields) {
  const groups = {};
  
  fields.forEach(field => {
    // Determine group based on field name patterns
    let groupName = 'Outros';
    
    if (field.includes('diametro') || field.includes('diameter')) {
      groupName = 'Dimensões';
    } else if (field.includes('material') || field.includes('corpo') || field.includes('housing')) {
      groupName = 'Materiais';
    } else if (field.includes('conexao') || field.includes('connection') || field.includes('rosca')) {
      groupName = 'Conexões';
    } else if (field.includes('pressao') || field.includes('pressure') || field.includes('classe')) {
      groupName = 'Pressão';
    } else if (field.includes('tipo') || field.includes('type') || field.includes('construcao')) {
      groupName = 'Tipo/Construção';
    } else if (field.includes('fabricante') || field.includes('manufacturer') || field.includes('marca')) {
      groupName = 'Fabricante';
    } else if (field.includes('sinal') || field.includes('signal') || field.includes('saida') || field.includes('output')) {
      groupName = 'Sinal/Saída';
    } else if (field.includes('faixa') || field.includes('range') || field.includes('medicao')) {
      groupName = 'Faixa de Medição';
    }
    
    if (!groups[groupName]) {
      groups[groupName] = [];
    }
    groups[groupName].push(field);
  });
  
  return groups;
}

/**
 * Gets available values for a filter field from current products
 */
function getAvailableFilterValues(field, products) {
  const values = new Set();
  
  products.forEach(p => {
    if (p.filters && p.filters[field]) {
      values.add(String(p.filters[field]));
    }
  });
  
  return Array.from(values).sort();
}

/**
 * Sets up collapsible filter sections with checkboxes
 */
function setupCollapsibleFilters(container) {
  const headers = container.querySelectorAll('.collapsible-header');
  
  headers.forEach(header => {
    const toggleCollapse = () => {
      const groupName = header.dataset.group;
      const content = container.querySelector(`[data-content="${groupName}"]`);
      const chevron = header.querySelector('.chevron');
      const isExpanded = header.getAttribute('aria-expanded') === 'true';
      
      if (isExpanded) {
        header.setAttribute('aria-expanded', 'false');
        content.style.display = 'none';
        chevron.textContent = '▶';
      } else {
        header.setAttribute('aria-expanded', 'true');
        content.style.display = 'block';
        chevron.textContent = '▼';
      }
    };
    
    header.addEventListener('click', toggleCollapse);
    header.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggleCollapse();
      }
    });
  });
}

/**
 * Updates available filter values based on current filtered products
 */
function updateAvailableFilterValues(products) {
  const dynamicFiltersContainer = document.getElementById('dynamicFilters');
  if (!dynamicFiltersContainer) return;
  
  // Get all filter fields from current category
  if (state.filters.categories.length !== 1) return;
  
  const selectedCategory = state.filters.categories[0];
  const filterFields = (CONFIG.CATEGORY_FILTERS[selectedCategory] || [])
    .filter(field => field !== 'part_number');
  
  const filterGroups = groupFiltersBySection(filterFields);
  
  // Rebuild filter sections with updated values
  Object.entries(filterGroups).forEach(([groupName, fields]) => {
    const content = dynamicFiltersContainer.querySelector(`[data-content="${escapeHTML(groupName)}"]`);
    if (!content) return;
    
    // Rebuild checkboxes for each field
    fields.forEach(field => {
      const fieldContainer = content.querySelector(`[data-field-container="${escapeHTML(field)}"]`);
      if (!fieldContainer) return;
      
      const availableValues = getAvailableFilterValues(field, products);
      const checkboxContainer = fieldContainer.querySelector('.checkbox-list');
      
      // Get currently selected values for this field
      const selectedValues = state.filters.dynamicFilters[field] || [];
      
      // Normalize selectedValues to always be an array
      const selectedArray = Array.isArray(selectedValues) 
        ? selectedValues 
        : (selectedValues ? [selectedValues] : []);
      
      // Merge available values with selected values (to allow unchecking)
      const allValues = new Set([...availableValues, ...selectedArray]);
      const sortedValues = Array.from(allValues).sort();
      
      if (sortedValues.length === 0) {
        checkboxContainer.innerHTML = '<p class="no-options">Nenhuma opção disponível</p>';
        return;
      }
      
      checkboxContainer.innerHTML = sortedValues.map(value => {
        const isChecked = selectedArray.includes(value);
        const isAvailable = availableValues.includes(value);
        
        // NEVER disable checked checkboxes - user must be able to uncheck
        const isDisabled = false; // Always allow interaction
        
        return `
          <div class="filter-checkbox ${!isAvailable && isChecked ? 'unavailable-selected' : ''}">
            <input 
              type="checkbox" 
              id="filter-${escapeHTML(field)}-${escapeHTML(value)}"
              value="${escapeHTML(value)}"
              data-filter="${escapeHTML(field)}"
              ${isChecked ? 'checked' : ''}
              ${isDisabled ? 'disabled' : ''}
            >
            <label for="filter-${escapeHTML(field)}-${escapeHTML(value)}">
              ${escapeHTML(value)}
              ${!isAvailable && isChecked ? ' <span class="no-results-badge">(sem resultados)</span>' : ''}
              ${!isAvailable && !isChecked ? ' <span class="unavailable-hint">(indisponível)</span>' : ''}
            </label>
          </div>
        `;
      }).join('');
      
      // Re-attach event listeners
      checkboxContainer.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
        checkbox.addEventListener('change', handleFilterCheckboxChange);
      });
    });
  });
  
  // Update active count badges
  updateActiveFilterCounts(dynamicFiltersContainer);
}

/**
 * Handles filter checkbox change
 */
function handleFilterCheckboxChange(e) {
  console.log('🔄 Checkbox clicked!', {
    field: e.target.dataset.filter,
    value: e.target.value,
    checked: e.target.checked
  });
  
  const field = e.target.dataset.filter;
  const value = e.target.value;
  const isChecked = e.target.checked;
  
  // Remove auto-filled classes when user interacts
  e.target.classList.remove('auto-filled');
  const parentDiv = e.target.closest('.filter-checkbox');
  if (parentDiv) {
    parentDiv.classList.remove('auto-filled-item');
    parentDiv.removeAttribute('title');
  }
  
  if (!state.filters.dynamicFilters[field]) {
    state.filters.dynamicFilters[field] = [];
  }
  
  if (!Array.isArray(state.filters.dynamicFilters[field])) {
    state.filters.dynamicFilters[field] = [state.filters.dynamicFilters[field]];
  }
  
  if (isChecked) {
    if (!state.filters.dynamicFilters[field].includes(value)) {
      state.filters.dynamicFilters[field].push(value);
      console.log('✅ Added filter:', field, '=', value);
    }
  } else {
    state.filters.dynamicFilters[field] = state.filters.dynamicFilters[field].filter(v => v !== value);
    console.log('❌ Removed filter:', field, '=', value);
    if (state.filters.dynamicFilters[field].length === 0) {
      delete state.filters.dynamicFilters[field];
      console.log('🗑️ Deleted empty filter field:', field);
    }
  }
  
  console.log('📊 Current filters:', state.filters.dynamicFilters);
      applyFilters();
}

/**
 * Updates active filter count badges
 */
function updateActiveFilterCounts(container) {
  const countBadges = container.querySelectorAll('[data-group-count]');
  
  countBadges.forEach(badge => {
    const groupName = badge.dataset.groupCount;
    const content = container.querySelector(`[data-content="${groupName}"]`);
    
    if (content) {
      const checkedBoxes = content.querySelectorAll('input[type="checkbox"]:checked');
      const count = checkedBoxes.length;
      
      if (count > 0) {
        badge.textContent = `(${count})`;
        badge.style.display = 'inline';
      } else {
        badge.style.display = 'none';
      }
    }
  });
}

/**
 * Auto-fills empty filters when only 1 product remains
 * WITHOUT triggering applyFilters again (to avoid infinite loop)
 */
function autoFillFiltersForSingleProduct(product) {
  const dynamicFiltersContainer = document.getElementById('dynamicFilters');
  if (!dynamicFiltersContainer || !product.filters) return;
  
  console.log('🎯 Auto-filling filters for product:', product.name || product.nome);
  
  // Track if we made any changes
  let hasChanges = false;
  
  // Get all unchecked checkboxes
  const checkboxes = dynamicFiltersContainer.querySelectorAll('input[type="checkbox"]:not(:checked)');
  console.log('📋 Found', checkboxes.length, 'unchecked checkboxes');
  
  checkboxes.forEach(checkbox => {
    const field = checkbox.dataset.filter;
    const value = checkbox.value;
    
    // Check if this value matches the product
    if (product.filters[field] && String(product.filters[field]) === value) {
      console.log('✨ Auto-filling:', field, '=', value);
      
      // Mark the checkbox visually
      checkbox.checked = true;
      checkbox.classList.add('auto-filled');
      
      // Add visual indicator to parent
      const parentDiv = checkbox.closest('.filter-checkbox');
      if (parentDiv) {
        parentDiv.classList.add('auto-filled-item');
        parentDiv.title = '✨ Preenchido automaticamente - você pode desmarcar';
      }
      
      // IMPORTANTE: Garantir que o event listener está anexado
      // Remove listener antigo (se existir) e adiciona novo
      checkbox.removeEventListener('change', handleFilterCheckboxChange);
      checkbox.addEventListener('change', handleFilterCheckboxChange);
      
      // Update state WITHOUT calling applyFilters
      if (!state.filters.dynamicFilters[field]) {
        state.filters.dynamicFilters[field] = [];
      }
      if (!Array.isArray(state.filters.dynamicFilters[field])) {
        state.filters.dynamicFilters[field] = [state.filters.dynamicFilters[field]];
      }
      if (!state.filters.dynamicFilters[field].includes(value)) {
        state.filters.dynamicFilters[field].push(value);
        hasChanges = true;
      }
    }
  });
  
  // Update count badges only (don't re-render)
  if (hasChanges) {
    updateActiveFilterCounts(dynamicFiltersContainer);
    showToast('✨ Filtros preenchidos automaticamente - você pode ajustá-los');
    console.log('✅ Auto-fill complete. Current filters:', state.filters.dynamicFilters);
  }
}

/**
 * Clears dynamic filter inputs
 */
function clearDynamicFilters() {
  const dynamicFiltersContainer = document.getElementById('dynamicFilters');
  if (dynamicFiltersContainer) {
    dynamicFiltersContainer.innerHTML = '';
  }
}

/**
 * Handles view product details
 */
function handleViewDetails(productId) {
  const product = state.products.find(p => p.id === productId);
  if (product) {
    showProductModal(product, handleAddToCart);
  }
}

/**
 * Handles add to cart
 */
function handleAddToCart(productId) {
  const product = state.products.find(p => p.id === productId);
  if (!product) return;
  
  if (state.cart.find(item => item.id === productId)) {
    showToast('Produto já está no carrinho!', true);
    return;
  }
  
  state.cart.push(product);
  persistCart();
  updateCartCount(state.cart.length);
  showToast('Produto adicionado ao carrinho!');
}

// ========================================
// Cart Management
// ========================================

/**
 * Handles remove from cart
 */
function handleRemoveFromCart(productId) {
  state.cart = state.cart.filter(item => item.id !== productId);
  persistCart();
  updateCartCount(state.cart.length);
  renderCartSection();
  showToast('Produto removido do carrinho!');
}

/**
 * Renders cart section
 */
function renderCartSection() {
  const container = document.getElementById('cartItems');
  renderCart(state.cart, container, handleRemoveFromCart);
}

/**
 * Handles PDF download
 */
async function handleDownloadPDF() {
  const proposalNameInput = document.getElementById('proposalName');
  const proposalName = proposalNameInput?.value.trim();
  
  if (!validateRequired(proposalName)) {
    showToast('Por favor, insira um nome para a proposta!', true);
    return;
  }
  
  if (state.cart.length === 0) {
    showToast('Carrinho vazio!', true);
    return;
  }
  
  if (!state.currentUser) {
    showToast('Faça login para continuar!', true);
    return;
  }
  
  try {
    // Map cart products to backend schema (nome, categoria, descricao)
    const produtosBackend = state.cart.map(item => ({
      id: item.id,
      nome: item.name || item.nome,
      descricao: item.description || item.descricao || '',
      categoria: item.category || item.categoria,
      filters: item.filters || {}
    }));
    
    // Save to history
    await saveProposal({
      cnpj: state.currentUser.cnpj,
      nome: proposalName,
      pessoa: state.currentUser.nome,
      acao: 'download',
      produtos: produtosBackend
    });
    
    // Generate PDF (uses different schema with filters)
    const produtosPdf = state.cart.map(item => ({
      id: item.id,
      name: item.name || item.nome,
      filters: item.filters || {}
    }));
    
    const blob = await generatePdf({
      cnpj: state.currentUser.cnpj,
      nome: proposalName,
      pessoa: state.currentUser.nome,
      produtos: produtosPdf
    });
    
    downloadBlob(blob, `Proposta-${sanitizeFilename(proposalName)}.pdf`);
    showToast('PDF gerado com sucesso!');
    
    // Clear cart
    state.cart = [];
    persistCart();
    updateCartCount(0);
    if (proposalNameInput) proposalNameInput.value = '';
    renderCartSection();
    
  } catch (error) {
    console.error('Error generating PDF:', error);
    showToast('Erro ao gerar PDF: ' + error.message, true);
  }
}

/**
 * Handles send email
 */
async function handleSendEmail(emailTo) {
  const proposalNameInput = document.getElementById('proposalName');
  const proposalName = proposalNameInput?.value.trim();
  
  if (!validateRequired(proposalName)) {
    showToast('Por favor, insira um nome para a proposta!', true);
    return;
  }
  
  if (!validateEmail(emailTo)) {
    showToast('Por favor, insira um email válido!', true);
    return;
  }
  
  if (state.cart.length === 0) {
    showToast('Carrinho vazio!', true);
    return;
  }
  
  if (!state.currentUser) {
    showToast('Faça login para continuar!', true);
    return;
  }
  
  try {
    closeModal('emailModal');
    
    // Map cart products to backend schema (nome, categoria, descricao)
    const produtosBackend = state.cart.map(item => ({
      id: item.id,
      nome: item.name || item.nome,
      descricao: item.description || item.descricao || '',
      categoria: item.category || item.categoria,
      filters: item.filters || {}
    }));
    
    // Save to history
    await saveProposal({
      cnpj: state.currentUser.cnpj,
      nome: proposalName,
      pessoa: state.currentUser.nome,
      acao: 'email',
      produtos: produtosBackend
    });
    
    // Send email (uses PDF schema with filters)
    const produtosPdf = state.cart.map(item => ({
      id: item.id,
      name: item.name || item.nome,
      filters: item.filters || {}
    }));
    
    await sendProposalEmail({
      cnpj: state.currentUser.cnpj,
      nome: proposalName,
      pessoa: state.currentUser.nome,
      produtos: produtosPdf,
      to: emailTo
    });
    
    showToast('Email enviado com sucesso!');
    
    // Clear cart
    state.cart = [];
    persistCart();
    updateCartCount(0);
    if (proposalNameInput) proposalNameInput.value = '';
    renderCartSection();
    
  } catch (error) {
    console.error('Error sending email:', error);
    showToast('Erro ao enviar email: ' + error.message, true);
  }
}

// ========================================
// History Management
// ========================================

/**
 * Loads history data from backend
 */
async function loadHistoryData() {
  if (!state.currentUser) {
    const container = document.getElementById('historyList');
    if (container) {
      container.innerHTML = '<div class="empty-state">Faça login para ver o histórico</div>';
    }
    return;
  }
  
  try {
    const data = await getHistory({
      cnpj: state.currentUser.cnpj,
      ...state.history.filters,
      limit: state.history.pagination.limit,
      offset: state.history.pagination.offset
    });
    
    state.history.items = data.items || [];
    state.history.pagination.total = data.total || 0;
    
    renderHistorySection();
  } catch (error) {
    console.error('Error loading history:', error);
    showToast('Erro ao carregar histórico', true);
  }
}

/**
 * Renders history section
 */
function renderHistorySection() {
  const container = document.getElementById('historyList');
  const paginationContainer = document.getElementById('historyPaginationContainer');
  
  renderHistory(state.history.items, container, handleRedownloadPDF);
  
  if (paginationContainer) {
    renderHistoryPagination(
      state.history.pagination,
      paginationContainer,
      (newOffset) => {
        state.history.pagination.offset = newOffset;
        loadHistoryData();
      }
    );
  }
}

/**
 * Handles history filter changes
 */
function handleHistoryFilterChange(filters) {
  state.history.filters = filters;
  state.history.pagination.offset = 0;
  loadHistoryData();
}

/**
 * Handles PDF redownload from history
 */
async function handleRedownloadPDF(historyId) {
  try {
    const item = await getHistoryItem(historyId);
    
    const blob = await generatePdf({
      cnpj: item.cnpj,
      nome: item.nome,
      pessoa: item.pessoa,
      produtos: item.produtos
    });
    
    downloadBlob(blob, `Proposta-${sanitizeFilename(item.nome)}.pdf`);
    showToast('PDF gerado novamente com sucesso!');
    
  } catch (error) {
    console.error('Error redownloading PDF:', error);
    showToast('Erro ao gerar PDF: ' + error.message, true);
  }
}

// ========================================
// Event Listeners Setup
// ========================================

/**
 * Sets up all event listeners
 */
function setupEventListeners() {
  // Login form
  const loginForm = document.getElementById('loginForm');
  const cnpjInput = document.getElementById('cnpj');
  
  if (loginForm) {
    loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const cnpj = cnpjInput?.value.trim() || '';
      const nome = document.getElementById('nomeUser')?.value.trim() || '';
      
      if (!validateCNPJ(cnpj)) {
        showToast('CNPJ inválido!', true);
        return;
      }
      
      if (!validateRequired(nome)) {
        showToast('Nome é obrigatório!', true);
        return;
      }
      
      login(cnpj, nome);
    });
  }
  
  // CNPJ formatting
  if (cnpjInput) {
    cnpjInput.addEventListener('input', (e) => {
      e.target.value = formatCNPJ(e.target.value);
    });
  }
  
  // Navigation buttons
  document.getElementById('catalogoBtn')?.addEventListener('click', () => showSection('catalogSection'));
  document.getElementById('carrinhoBtn')?.addEventListener('click', () => {
    if (!state.currentUser) return;
    showSection('cartSection');
    renderCartSection();
  });
  document.getElementById('historicoBtn')?.addEventListener('click', () => {
    if (!state.currentUser) return;
    showSection('historySection');
    loadHistoryData();
  });
  document.getElementById('logoutBtn')?.addEventListener('click', logout);
  
  // Cart actions
  document.getElementById('downloadPdfBtn')?.addEventListener('click', handleDownloadPDF);
  document.getElementById('sendEmailBtn')?.addEventListener('click', () => {
    const proposalName = document.getElementById('proposalName')?.value.trim();
    if (!validateRequired(proposalName)) {
      showToast('Por favor, insira um nome para a proposta!', true);
      return;
    }
    if (state.cart.length === 0) {
      showToast('Carrinho vazio!', true);
      return;
    }
    showEmailModal(handleSendEmail);
  });
  
  // History filters
  const historySection = document.getElementById('historySection');
  if (historySection) {
    setupHistoryFilters(historySection, handleHistoryFilterChange);
  }
}

// ========================================
// Application Initialization
// ========================================

/**
 * Initializes the application
 */
async function init() {
  console.log('🚀 Initializing QUALITEC Application...');
  
  // Load state from localStorage
  loadState();
  
  // Load products
  await loadProducts();
  
  // Setup modals
  setupModals();
  
  // Setup event listeners
  setupEventListeners();
  
  // Setup catalog filters
  setupCatalogFilters();
  
  // Update UI
  updateUserInfo();
  updateCartCount(state.cart.length);
  
  // Show appropriate section
  if (state.currentUser) {
    showSection('catalogSection');
    await renderCatalog();
  } else {
    showSection('loginSection');
  }
  
  // Add dynamic filters container to sidebar
  const filtersSidebar = document.querySelector('.filters-sidebar');
  if (filtersSidebar) {
    const dynamicFiltersDiv = document.createElement('div');
    dynamicFiltersDiv.id = 'dynamicFilters';
    filtersSidebar.appendChild(dynamicFiltersDiv);
  }
  
  // Add pagination container to history
  const historyContent = document.querySelector('.history-content');
  if (historyContent && !document.getElementById('historyPaginationContainer')) {
    const paginationDiv = document.createElement('div');
    paginationDiv.id = 'historyPaginationContainer';
    paginationDiv.style.marginTop = '16px';
    historyContent.appendChild(paginationDiv);
  }
  
  console.log('✅ Application initialized successfully');
}

// Start the application when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}

