/**
 * Helper Utilities
 * General purpose helper functions
 */

import { CONFIG } from '../config.js';

/**
 * Escapes HTML special characters to prevent XSS
 * @param {string} str - String to escape
 * @returns {string} Escaped string
 */
export function escapeHTML(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
    .replace(/`/g, '&#96;');
}

/**
 * Shows toast notification
 * @param {string} message - Message to display
 * @param {boolean} isError - Whether it's an error message
 */
export function showToast(message, isError = false) {
  const toast = document.getElementById('toast');
  const toastMessage = document.getElementById('toastMessage');
  
  if (!toast || !toastMessage) return;
  
  toastMessage.textContent = message;
  toast.classList.remove('hidden', 'error');
  
  if (isError) {
    toast.classList.add('error');
  }
  
  setTimeout(() => {
    toast.classList.add('hidden');
  }, CONFIG.TOAST_DURATION);
}

/**
 * Formats current date/time in Brazilian format
 * @returns {string} Formatted date/time
 */
export function getCurrentDateTime() {
  return new Date().toLocaleString('pt-BR');
}

/**
 * Formats price to Brazilian currency
 * @param {number} price - Price value
 * @returns {string} Formatted price
 */
export function formatPrice(price) {
  return new Intl.NumberFormat('pt-BR', {
    style: 'currency',
    currency: 'BRL'
  }).format(price);
}

/**
 * Debounces a function call
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in ms
 * @returns {Function} Debounced function
 */
export function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

/**
 * Persists data to localStorage
 * @param {string} key - Storage key
 * @param {any} data - Data to store
 */
export function persistToLocalStorage(key, data) {
  try {
    localStorage.setItem(key, JSON.stringify(data));
  } catch (error) {
    console.error('Error saving to localStorage:', error);
  }
}

/**
 * Retrieves data from localStorage
 * @param {string} key - Storage key
 * @returns {any} Retrieved data or null
 */
export function getFromLocalStorage(key) {
  try {
    const data = localStorage.getItem(key);
    return data ? JSON.parse(data) : null;
  } catch (error) {
    console.error('Error reading from localStorage:', error);
    return null;
  }
}

/**
 * Removes data from localStorage
 * @param {string} key - Storage key
 */
export function removeFromLocalStorage(key) {
  try {
    localStorage.removeItem(key);
  } catch (error) {
    console.error('Error removing from localStorage:', error);
  }
}

/**
 * Sanitizes filename for safe download
 * @param {string} name - Original filename
 * @returns {string} Sanitized filename
 */
export function sanitizeFilename(name) {
  return name.replace(/[^A-Za-z0-9._-]+/g, '_');
}

/**
 * Creates a download link for a blob
 * @param {Blob} blob - Blob data
 * @param {string} filename - Filename for download
 */
export function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

/**
 * Converts object to query string
 * @param {Object} params - Parameters object
 * @returns {string} Query string
 */
export function objectToQueryString(params) {
  const searchParams = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== '') {
      searchParams.set(key, String(value));
    }
  });
  return searchParams.toString();
}

/**
 * Capitalizes first letter of string
 * @param {string} str - String to capitalize
 * @returns {string} Capitalized string
 */
export function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

/**
 * Formats filter field name to display label
 * @param {string} fieldName - Field name (e.g., 'part_number')
 * @returns {string} Display label (e.g., 'Part Number')
 */
export function formatFilterLabel(fieldName) {
  return fieldName
    .split('_')
    .map(word => capitalize(word))
    .join(' ');
}

/**
 * Groups array by key
 * @param {Array} array - Array to group
 * @param {string} key - Key to group by
 * @returns {Object} Grouped object
 */
export function groupBy(array, key) {
  return array.reduce((result, item) => {
    const group = item[key];
    if (!result[group]) {
      result[group] = [];
    }
    result[group].push(item);
    return result;
  }, {});
}

