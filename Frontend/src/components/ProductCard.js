/**
 * Product Card Component
 * Renders individual product cards in the catalog
 */

import { escapeHTML, formatPrice } from '../utils/helpers.js';

/**
 * Renders a product card
 * @param {Object} product - Product data
 * @param {Function} onViewDetails - Callback for view details
 * @param {Function} onAddToCart - Callback for add to cart
 * @returns {HTMLElement} Product card element
 */
export function renderProductCard(product, onViewDetails, onAddToCart) {
  const card = document.createElement('div');
  card.className = 'product-card';
  card.dataset.productId = product.id;
  
  // Use local fallback image instead of external placeholder (fixes ERR_NAME_NOT_RESOLVED)
  const imageUrl = product.image && !product.image.includes('placeholder.com') 
    ? product.image 
    : '/logo.png';  // Fallback to local logo
  
  const priceFormatted = typeof product.price === 'number' 
    ? formatPrice(product.price) 
    : escapeHTML(product.price);
  
  card.innerHTML = `
    <div class="product-image">
      <img 
        src="${escapeHTML(imageUrl)}" 
        alt="${escapeHTML(product.name)}"
        onerror="this.onerror=null; this.src='/logo.png';"
      >
    </div>
    <div class="product-info">
      <span class="product-category">${escapeHTML(product.category)}</span>
      <h3 class="product-name">${escapeHTML(product.name)}</h3>
      <p class="product-description">${escapeHTML(product.description || '')}</p>
      <div class="product-price">${priceFormatted}</div>
      <div class="product-actions">
        <button class="btn btn--secondary btn--sm btn-details" data-product-id="${escapeHTML(product.id)}">
          Ver Detalhes
        </button>
        <button class="btn btn--primary btn--sm btn-add-cart" data-product-id="${escapeHTML(product.id)}">
          Adicionar
        </button>
      </div>
    </div>
  `;
  
  // Attach event listeners
  const detailsBtn = card.querySelector('.btn-details');
  const addCartBtn = card.querySelector('.btn-add-cart');
  
  detailsBtn?.addEventListener('click', () => onViewDetails(product.id));
  addCartBtn?.addEventListener('click', () => onAddToCart(product.id));
  
  return card;
}

/**
 * Renders product grid
 * @param {Array} products - Array of products
 * @param {HTMLElement} container - Container element
 * @param {Function} onViewDetails - Callback for view details
 * @param {Function} onAddToCart - Callback for add to cart
 * @param {Object} pagination - Pagination info {current, total, perPage}
 */
export function renderProductGrid(products, container, onViewDetails, onAddToCart, pagination = null) {
  if (!container) return;
  
  container.innerHTML = '';
  
  if (!products || products.length === 0) {
    container.innerHTML = '<div class="empty-state">Nenhum produto encontrado</div>';
    return;
  }
  
  // Apply pagination if provided
  let displayProducts = products;
  if (pagination) {
    const start = (pagination.current - 1) * pagination.perPage;
    const end = start + pagination.perPage;
    displayProducts = products.slice(start, end);
  }
  
  displayProducts.forEach(product => {
    const card = renderProductCard(product, onViewDetails, onAddToCart);
    container.appendChild(card);
  });
}

/**
 * Renders pagination controls
 * @param {number} totalItems - Total number of items
 * @param {number} perPage - Items per page
 * @param {number} currentPage - Current page number
 * @param {HTMLElement} container - Container for pagination
 * @param {Function} onPageChange - Callback when page changes
 */
export function renderPagination(totalItems, perPage, currentPage, container, onPageChange) {
  if (!container) return;
  
  const totalPages = Math.ceil(totalItems / perPage);
  
  if (totalPages <= 1) {
    container.innerHTML = '';
    return;
  }
  
  container.innerHTML = `
    <div class="pagination">
      <button 
        class="btn btn--secondary btn--sm" 
        id="prevPage" 
        ${currentPage <= 1 ? 'disabled' : ''}
      >
        Anterior
      </button>
      <span class="pagination-info">
        Página ${currentPage} de ${totalPages}
      </span>
      <button 
        class="btn btn--secondary btn--sm" 
        id="nextPage" 
        ${currentPage >= totalPages ? 'disabled' : ''}
      >
        Próxima
      </button>
    </div>
  `;
  
  const prevBtn = container.querySelector('#prevPage');
  const nextBtn = container.querySelector('#nextPage');
  
  prevBtn?.addEventListener('click', () => {
    if (currentPage > 1) onPageChange(currentPage - 1);
  });
  
  nextBtn?.addEventListener('click', () => {
    if (currentPage < totalPages) onPageChange(currentPage + 1);
  });
}

