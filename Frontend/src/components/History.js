/**
 * History Component
 * Displays proposal history with pagination
 */

import { escapeHTML } from '../utils/helpers.js';

/**
 * Renders history list
 * @param {Array} historyItems - Array of history items
 * @param {HTMLElement} container - Container element
 * @param {Function} onRedownload - Callback for re-downloading PDF
 */
export function renderHistory(historyItems, container, onRedownload) {
  if (!container) return;
  
  if (!historyItems || historyItems.length === 0) {
    container.innerHTML = '<div class="empty-state">Nenhuma proposta encontrada</div>';
    return;
  }
  
  container.innerHTML = '';
  
  historyItems.forEach(item => {
    const historyItem = document.createElement('div');
    historyItem.className = 'history-item';
    historyItem.dataset.historyId = item.id;
    
    const statusText = item.acao === 'download' ? 'Download PDF' : 'Envio Email';
    const statusClass = item.acao === 'download' ? 'status-download' : 'status-email';
    const date = item.created_at || item.data || '';
    
    const productsHTML = (item.produtos || [])
      .map(p => `<div class="history-product">${escapeHTML(p.nome || p.name || '')}</div>`)
      .join('');
    
    historyItem.innerHTML = `
      <div class="history-item-header">
        <div>
          <div class="history-item-title">${escapeHTML(item.nome)}</div>
          <div class="history-item-meta">
            ${escapeHTML(date)} • ${escapeHTML(item.pessoa)} • 
            <span class="${statusClass}">${statusText}</span>
          </div>
        </div>
        <div class="history-item-actions">
          <button 
            class="btn btn--secondary btn--sm btn-redownload" 
            data-history-id="${item.id}"
          >
            Download PDF
          </button>
        </div>
      </div>
      <div class="history-item-products">
        ${productsHTML}
      </div>
    `;
    
    const redownloadBtn = historyItem.querySelector('.btn-redownload');
    redownloadBtn?.addEventListener('click', () => onRedownload(item.id));
    
    container.appendChild(historyItem);
  });
}

/**
 * Renders history pagination
 * @param {Object} paginationInfo - Pagination data
 * @param {number} paginationInfo.total - Total items
 * @param {number} paginationInfo.limit - Items per page
 * @param {number} paginationInfo.offset - Current offset
 * @param {HTMLElement} container - Container element
 * @param {Function} onPageChange - Callback when page changes
 */
export function renderHistoryPagination(paginationInfo, container, onPageChange) {
  if (!container) return;
  
  const { total, limit, offset } = paginationInfo;
  const currentPage = Math.floor(offset / limit) + 1;
  const totalPages = Math.max(1, Math.ceil(total / limit));
  
  container.innerHTML = `
    <div class="history-pagination">
      <button 
        class="btn btn--secondary btn--sm" 
        id="historyPrev" 
        ${offset <= 0 ? 'disabled' : ''}
      >
        Anterior
      </button>
      <span id="historyPageInfo">Página ${currentPage} de ${totalPages}</span>
      <button 
        class="btn btn--secondary btn--sm" 
        id="historyNext" 
        ${(offset + limit) >= total ? 'disabled' : ''}
      >
        Próxima
      </button>
    </div>
  `;
  
  const prevBtn = container.querySelector('#historyPrev');
  const nextBtn = container.querySelector('#historyNext');
  
  prevBtn?.addEventListener('click', () => {
    const newOffset = Math.max(0, offset - limit);
    onPageChange(newOffset);
  });
  
  nextBtn?.addEventListener('click', () => {
    if ((offset + limit) < total) {
      onPageChange(offset + limit);
    }
  });
}

/**
 * Renders history filters
 * @param {HTMLElement} container - Container element
 * @param {Function} onFilterChange - Callback when filters change
 */
export function setupHistoryFilters(container, onFilterChange) {
  if (!container) return;
  
  const searchInput = container.querySelector('#historySearch');
  const actionFilter = container.querySelector('#historyActionFilter');
  const dateFrom = container.querySelector('#historyFrom');
  const dateTo = container.querySelector('#historyTo');
  
  const handleChange = () => {
    onFilterChange({
      q: searchInput?.value || '',
      acao: actionFilter?.value || '',
      from: dateFrom?.value || '',
      to: dateTo?.value || ''
    });
  };
  
  searchInput?.addEventListener('input', handleChange);
  actionFilter?.addEventListener('change', handleChange);
  dateFrom?.addEventListener('change', handleChange);
  dateTo?.addEventListener('change', handleChange);
}

