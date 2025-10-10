/**
 * API Service
 * Handles all HTTP requests to backend
 */

import { CONFIG } from '../config.js';
import { stripCNPJ } from '../utils/validators.js';
import { objectToQueryString } from '../utils/helpers.js';

// ========================================
// JWT Token Management
// ========================================

/**
 * Gets the current JWT access token from localStorage
 * @returns {string|null} Access token or null
 */
function getAccessToken() {
  return localStorage.getItem('access_token');
}

/**
 * Gets the current JWT refresh token from localStorage
 * @returns {string|null} Refresh token or null
 */
function getRefreshToken() {
  return localStorage.getItem('refresh_token');
}

/**
 * Saves JWT tokens to localStorage
 * @param {string} accessToken - JWT access token
 * @param {string} refreshToken - JWT refresh token
 */
export function saveTokens(accessToken, refreshToken) {
  localStorage.setItem('access_token', accessToken);
  localStorage.setItem('refresh_token', refreshToken);
}

/**
 * Clears JWT tokens from localStorage
 */
export function clearTokens() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
}

// ========================================
// HTTP Request Handler
// ========================================

/**
 * Makes HTTP request with error handling and JWT auth
 * @param {string} endpoint - API endpoint
 * @param {Object} options - Fetch options
 * @param {boolean} options.skipAuth - Skip JWT auth header
 * @returns {Promise} Response data
 */
async function request(endpoint, options = {}) {
  const url = `${CONFIG.API_BASE}${endpoint}`;
  
  const defaultHeaders = {
    'Content-Type': 'application/json',
    ...options.headers
  };
  
  // Add JWT token to headers if available and not skipped
  const token = getAccessToken();
  if (token && !options.skipAuth) {
    defaultHeaders['Authorization'] = `Bearer ${token}`;
    console.log('🔑 Using JWT token for authentication');
  } else if (!options.skipAuth) {
    console.warn('⚠️ No JWT token available for authentication');
  }
  
  const finalOptions = {
    ...options,
    headers: defaultHeaders
  };
  
  // Enhanced debugging: log request details
  console.log(`🚀 API Request [${options.method || 'GET'}] ${endpoint}`, {
    body: options.body ? JSON.parse(options.body) : null,
    headers: defaultHeaders
  });
  
  try {
    const response = await fetch(url, finalOptions);
    
    // For blob responses (PDF downloads)
    if (options.responseType === 'blob') {
      if (!response.ok) {
        const errorText = await response.text();
        console.error(`❌ API ERROR [${endpoint}]`, {
          status: response.status,
          statusText: response.statusText,
          body: errorText,
          requestBody: options.body
        });
        throw new Error(errorText || `HTTP ${response.status}`);
      }
      console.log(`✅ API Success [${endpoint}] - Blob received`);
      return await response.blob();
    }
    
    // For JSON responses - read as text first to handle non-JSON responses
    const text = await response.text();
    let data;
    
    try {
      data = text ? JSON.parse(text) : {};
    } catch (parseError) {
      console.error(`❌ API ERROR [${endpoint}] - Invalid JSON response`, {
        status: response.status,
        statusText: response.statusText,
        responseText: text.substring(0, 500), // First 500 chars
        requestBody: options.body
      });
      throw new Error(`Invalid JSON response: ${text.substring(0, 100)}`);
    }
    
    if (!response.ok) {
      // Enhanced error logging with validation details
      console.error(`❌ API ERROR [${endpoint}]`, {
        status: response.status,
        statusText: response.statusText,
        error: data.error,
        details: data.details, // Pydantic validation errors
        requestBody: options.body ? JSON.parse(options.body) : null
      });
      
      // Format error message with validation details
      let errorMessage = data.error || `HTTP ${response.status}`;
      if (data.details && Array.isArray(data.details)) {
        const validationErrors = data.details.map(d => `${d.loc?.join('.')}: ${d.msg}`).join(', ');
        errorMessage += ` - ${validationErrors}`;
      }
      
      throw new Error(errorMessage);
    }
    
    console.log(`✅ API Success [${endpoint}]`, data);
    return data;
  } catch (error) {
    // Final catch for network errors
    if (error instanceof TypeError && error.message.includes('fetch')) {
      console.error(`🌐 Network Error [${endpoint}]`, error);
      throw new Error('Erro de conexão com o servidor. Verifique sua internet.');
    }
    throw error;
  }
}

// ========================================
// Authentication APIs
// ========================================

/**
 * Simple login/register (CNPJ + name only, no password)
 * @param {string} cnpj - User CNPJ
 * @param {string} nome - User name
 * @returns {Promise} Auth response with tokens
 */
export async function simpleLogin(cnpj, nome) {
  const response = await request('/api/auth/simple-login', {
    method: 'POST',
    body: JSON.stringify({
      cnpj: stripCNPJ(cnpj),
      nome: nome.trim()
    }),
    skipAuth: true  // No token needed for login
  });
  
  // Save tokens
  if (response.access_token && response.refresh_token) {
    saveTokens(response.access_token, response.refresh_token);
  }
  
  return response;
}

/**
 * Creates or updates a user (deprecated - use simpleLogin instead)
 * @param {string} cnpj - User CNPJ
 * @param {string} nome - User name
 * @returns {Promise} User data
 * @deprecated Use simpleLogin() instead
 */
export async function createUser(cnpj, nome) {
  // Redirect to simpleLogin for backward compatibility
  return simpleLogin(cnpj, nome);
}

/**
 * Saves a proposal to history
 * @param {Object} proposal - Proposal data
 * @param {string} proposal.cnpj - User CNPJ
 * @param {string} proposal.nome - Proposal name
 * @param {string} proposal.pessoa - User name
 * @param {string} proposal.acao - Action type ('download' or 'email')
 * @param {Array} proposal.produtos - Products array
 * @returns {Promise} History entry
 */
export async function saveProposal(proposal) {
  return request('/api/history', {
    method: 'POST',
    body: JSON.stringify({
      cnpj: stripCNPJ(proposal.cnpj),
      nome: proposal.nome,
      pessoa: proposal.pessoa,
      acao: proposal.acao,
      produtos: proposal.produtos
    })
  });
}

/**
 * Gets history with filters and pagination
 * @param {Object} params - Query parameters
 * @param {string} params.cnpj - Filter by CNPJ
 * @param {string} params.acao - Filter by action
 * @param {string} params.q - Search query
 * @param {string} params.from - Date from
 * @param {string} params.to - Date to
 * @param {number} params.limit - Items per page
 * @param {number} params.offset - Offset for pagination
 * @returns {Promise} History data
 */
export async function getHistory(params) {
  const queryString = objectToQueryString({
    cnpj: params.cnpj ? stripCNPJ(params.cnpj) : null,
    acao: params.acao,
    q: params.q,
    from: params.from,
    to: params.to,
    limit: params.limit || CONFIG.HISTORY_PER_PAGE,
    offset: params.offset || 0
  });
  
  return request(`/api/history?${queryString}`);
}

/**
 * Gets a single history item by ID
 * @param {number} id - History item ID
 * @returns {Promise} History item
 */
export async function getHistoryItem(id) {
  return request(`/api/history/${id}`);
}

/**
 * Generates PDF for proposal (uses sync endpoint)
 * @param {Object} data - Proposal data
 * @param {string} data.cnpj - User CNPJ
 * @param {string} data.nome - Proposal name
 * @param {string} data.pessoa - User name
 * @param {Array} data.produtos - Products array
 * @returns {Promise<Blob>} PDF blob
 */
export async function generatePdf(data) {
  return request('/api/proposal/pdf/sync', {
    method: 'POST',
    body: JSON.stringify({
      cnpj: stripCNPJ(data.cnpj),
      nome: data.nome,
      pessoa: data.pessoa,
      produtos: data.produtos
    }),
    responseType: 'blob'
  });
}

/**
 * Generates PDF asynchronously (if backend supports Celery)
 * @param {Object} data - Proposal data
 * @returns {Promise} Task info with task_id
 */
export async function generatePdfAsync(data) {
  return request('/api/proposal/pdf', {
    method: 'POST',
    body: JSON.stringify({
      cnpj: stripCNPJ(data.cnpj),
      nome: data.nome,
      pessoa: data.pessoa,
      produtos: data.produtos
    })
  });
}

/**
 * Gets task status (for async PDF generation)
 * @param {string} taskId - Task ID
 * @returns {Promise} Task status
 */
export async function getTaskStatus(taskId) {
  return request(`/api/tasks/${taskId}`);
}

/**
 * Sends proposal via email
 * @param {Object} data - Email data
 * @param {string} data.cnpj - User CNPJ
 * @param {string} data.nome - Proposal name
 * @param {string} data.pessoa - User name
 * @param {Array} data.produtos - Products array
 * @param {string} data.to - Recipient email
 * @returns {Promise} Email send result
 */
export async function sendProposalEmail(data) {
  return request('/api/proposal/email', {
    method: 'POST',
    body: JSON.stringify({
      cnpj: stripCNPJ(data.cnpj),
      nome: data.nome,
      pessoa: data.pessoa,
      produtos: data.produtos,
      to: data.to
    })
  });
}

/**
 * Uploads product image
 * @param {File} file - Image file
 * @returns {Promise} Upload result with URL
 */
export async function uploadImage(file) {
  const formData = new FormData();
  formData.append('image', file);
  
  return request('/api/media/upload', {
    method: 'POST',
    headers: {}, // Let browser set Content-Type for FormData
    body: formData
  });
}

