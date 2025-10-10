/**
 * Validation Utilities
 * Functions for validating and formatting user input
 */

/**
 * Validates Brazilian CNPJ (14 digits)
 * @param {string} cnpj - CNPJ string with or without formatting
 * @returns {boolean} True if valid
 */
export function validateCNPJ(cnpj) {
  const cleaned = cnpj.replace(/\D/g, '');
  return cleaned.length === 14;
}

/**
 * Formats CNPJ with mask: 00.000.000/0000-00
 * @param {string} value - Raw CNPJ string
 * @returns {string} Formatted CNPJ
 */
export function formatCNPJ(value) {
  return value
    .replace(/\D/g, '')
    .replace(/(\d{2})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1.$2')
    .replace(/(\d{3})(\d)/, '$1/$2')
    .replace(/(\d{4})(\d{1,2})/, '$1-$2')
    .replace(/(-\d{2})\d+?$/, '$1');
}

/**
 * Strips CNPJ formatting to get only digits
 * @param {string} cnpj - Formatted CNPJ
 * @returns {string} Digits only
 */
export function stripCNPJ(cnpj) {
  return cnpj.replace(/\D/g, '');
}

/**
 * Validates email format
 * @param {string} email - Email address
 * @returns {boolean} True if valid
 */
export function validateEmail(email) {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return regex.test(email);
}

/**
 * Validates that a string is not empty after trimming
 * @param {string} value - String to validate
 * @returns {boolean} True if not empty
 */
export function validateRequired(value) {
  return value && value.trim().length > 0;
}

/**
 * Validates a positive number
 * @param {number|string} value - Value to validate
 * @returns {boolean} True if positive number
 */
export function validatePositiveNumber(value) {
  const num = parseFloat(value);
  return !isNaN(num) && num > 0;
}

