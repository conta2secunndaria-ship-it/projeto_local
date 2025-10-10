/**
 * Modal Component
 * Generic modal for displaying content
 */



/**
 * Shows product details modal
 * @param {Object} product - Product data
 * @param {Function} onAddToCart - Callback for add to cart
 */
export function showProductModal(product, onAddToCart) {
  const modal = document.getElementById('productModal');
  const modalTitle = document.getElementById('modalTitle');
  const modalBody = document.getElementById('modalBody');
  const addToCartBtn = document.getElementById('addToCartFromModal');
  
  if (!modal || !modalTitle || !modalBody) return;
  
  modalTitle.textContent = product.name;
  
  // Use local fallback image instead of external placeholder
  const imageUrl = product.image && !product.image.includes('placeholder.com') 
    ? product.image 
    : '/logo.png';  // Fallback to local logo
  
  
  
  // Build filters/specs display
  let filtersHTML = '';
  if (product.filters && Object.keys(product.filters).length > 0) {
    filtersHTML = '<div class="product-specs"><h4>Especificações Técnicas</h4><div class="specs-grid">';
    Object.entries(product.filters).forEach(([key, value]) => {
      if (value != null && value !== '') {
        const label = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
        filtersHTML += `
          <div class="spec-item">
            <span class="spec-label">${escapeHTML(label)}</span>
            <span class="spec-value">${escapeHTML(String(value))}</span>
          </div>
        `;
      }
    });
    filtersHTML += '</div></div>';
  }
  
  modalBody.innerHTML = `
    <div class="product-details">
      <div class="product-image-large">
        <img 
          src="${escapeHTML(imageUrl)}" 
          alt="${escapeHTML(product.name)}"
          onerror="this.onerror=null; this.src='/logo.png';"
        >
      </div>
      <div class="product-detail-info">
        <p><strong>Categoria:</strong> ${escapeHTML(product.category)}</p>
        <p><strong>Fabricante:</strong> ${escapeHTML(product.manufacturer || 'N/A')}</p>
       
        <p><strong>Descrição:</strong> ${escapeHTML(product.description || '')}</p>
      </div>
      ${filtersHTML}
    </div>
  `;
  
  // Setup add to cart button
  if (addToCartBtn) {
    const newBtn = addToCartBtn.cloneNode(true);
    addToCartBtn.parentNode?.replaceChild(newBtn, addToCartBtn);
    newBtn.addEventListener('click', () => {
      onAddToCart(product.id);
      closeModal('productModal');
    });
  }
  
  modal.classList.remove('hidden');
}

/**
 * Shows email confirmation modal
 * @param {Function} onConfirm - Callback when email is confirmed
 */
export function showEmailModal(onConfirm) {
  const modal = document.getElementById('emailModal');
  const emailInput = document.getElementById('emailTo');
  const confirmBtn = document.getElementById('confirmEmail');
  
  if (!modal) return;
  
  modal.classList.remove('hidden');
  emailInput?.focus();
  
  if (confirmBtn) {
    const newBtn = confirmBtn.cloneNode(true);
    confirmBtn.parentNode?.replaceChild(newBtn, confirmBtn);
    newBtn.addEventListener('click', () => {
      const email = emailInput?.value || '';
      onConfirm(email);
    });
  }
}

/**
 * Closes a modal by ID
 * @param {string} modalId - Modal element ID
 */
export function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add('hidden');
  }
}

/**
 * Sets up modal event listeners
 */
export function setupModals() {
  // Product modal close buttons
  const productModal = document.getElementById('productModal');
  const closeProductModal = document.getElementById('closeModal');
  const closeProductModalBtn = document.getElementById('closeModalBtn');
  
  closeProductModal?.addEventListener('click', () => closeModal('productModal'));
  closeProductModalBtn?.addEventListener('click', () => closeModal('productModal'));
  
  // Email modal close buttons
  const emailModal = document.getElementById('emailModal');
  const closeEmailModal = document.getElementById('closeEmailModal');
  const cancelEmail = document.getElementById('cancelEmail');
  
  closeEmailModal?.addEventListener('click', () => closeModal('emailModal'));
  cancelEmail?.addEventListener('click', () => closeModal('emailModal'));
  
  // Close on overlay click
  productModal?.addEventListener('click', (e) => {
    if (e.target === productModal) {
      closeModal('productModal');
    }
  });
  
  emailModal?.addEventListener('click', (e) => {
    if (e.target === emailModal) {
      closeModal('emailModal');
    }
  });
  
  // ESC key to close
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeModal('productModal');
      closeModal('emailModal');
    }
  });
}

