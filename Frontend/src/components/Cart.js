/**
 * Cart Component
 * Manages shopping cart display and actions
 */

import { escapeHTML, formatPrice } from '../utils/helpers.js';

/**
 * Renders cart items
 * @param {Array} cartItems - Array of cart items
 * @param {HTMLElement} container - Container element
 * @param {Function} onRemove - Callback for removing item
 */
export function renderCart(cartItems, container, onRemove) {
  if (!container) return;
  
  if (!cartItems || cartItems.length === 0) {
    container.innerHTML = '<div class="empty-cart">Carrinho vazio</div>';
    return;
  }
  
  container.innerHTML = '';
  
  cartItems.forEach(item => {
    const cartItem = document.createElement('div');
    cartItem.className = 'cart-item';
    cartItem.dataset.productId = item.id;
    
    const priceFormatted = typeof item.price === 'number' 
      ? formatPrice(item.price) 
      : escapeHTML(item.price || 'Preço não disponível');
    
    cartItem.innerHTML = `
      <div class="cart-item-info">
        <h4 class="cart-item-title">${escapeHTML(item.name)}</h4>
        <p class="cart-item-category">${escapeHTML(item.category)}</p>
        <p class="cart-item-description">${escapeHTML(item.description || '')}</p>
        <span class="cart-item-price">${priceFormatted}</span>
      </div>
      <button class="remove-item" data-product-id="${escapeHTML(item.id)}" title="Remover do carrinho">
        ×
      </button>
    `;
    
    const removeBtn = cartItem.querySelector('.remove-item');
    removeBtn?.addEventListener('click', () => onRemove(item.id));
    
    container.appendChild(cartItem);
  });
}

/**
 * Calculates cart totals
 * @param {Array} cartItems - Array of cart items
 * @returns {Object} Cart totals {subtotal, items}
 */
export function calculateCartTotals(cartItems) {
  let subtotal = 0;
  let items = cartItems.length;
  
  cartItems.forEach(item => {
    if (typeof item.price === '') {
      subtotal += item.price;
    }
  });
  
  return {
    subtotal,
    items,
    subtotalFormatted: formatPrice(subtotal)
  };
}

/**
 * Renders cart summary
 * @param {Array} cartItems - Array of cart items
 * @param {HTMLElement} container - Container element
 */
export function renderCartSummary(cartItems, container) {
  if (!container) return;
  
  const totals = calculateCartTotals(cartItems);
  
  container.innerHTML = `
    <div class="cart-summary">
      <div class="summary-row">
        <span>Total de itens:</span>
        <strong>${totals.items}</strong>
      </div>
      <div class="summary-row">
        <span>Subtotal:</span>
        <strong>${totals.subtotalFormatted}</strong>
      </div>
    </div>
  `;
}

/**
 * Updates cart counter badge
 * @param {number} count - Number of items in cart
 */
export function updateCartCount(count) {
  const cartCountEl = document.getElementById('carrinhoCount');
  if (cartCountEl) {
    cartCountEl.textContent = count || 0;
  }
}

