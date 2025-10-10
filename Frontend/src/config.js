/**
 * Application Configuration
 * Centralized configuration for API endpoints and app settings
 */

export const CONFIG = {
  // API Base URL - adjust for production
  API_BASE: window.location.hostname === 'localhost' 
    ? 'http://localhost:5000'
    : '/api',
  
  // Pagination settings
  PRODUCTS_PER_PAGE: 12,
  HISTORY_PER_PAGE: 10,
  
  // LocalStorage keys
  STORAGE_KEYS: {
    CURRENT_USER: 'qualitec_current_user',
    CART: 'qualitec_cart',
    FILTERS: 'qualitec_filters'
  },
  
  // Toast duration (ms)
  TOAST_DURATION: 3000,
  
  // Company info
  COMPANY: {
    name: 'QUALITEC COMERCIO E SERVICOS DE INSTRUMENTOS DE MEDICAO LTDA',
    tradeName: 'QUALITEC - INSTRUMENTOS DE MEDICAO',
    cnpj: '09.117.117/0001-24',
    address: 'Rua Fazenda Monte Alegre, 367, Jaraguá, São Paulo-SP',
    phone: '(11) 3902-3032',
    email: 'vendas@qualitecinstrumentos.com.br'
  },
  
  // Category filter fields mapping
  CATEGORY_FILTERS: {
    'TRANSMISSORES DE PRESSÃO': [
      'part_number', 'fabricante', 'tipo_medicao', 'sinal_saida',
      'faixa_trabalho', 'material_diafragma', 'conexao_processo', 'display'
    ],
    'MANÔMETROS': [
      'part_number', 'fabricante', 'tipo_medicao', 'diametro_nominal',
      'posicao_montagem', 'conexao_instrumento', 'material_invocorpo',
      'classe_exatidao', 'faixa_trabalho', 'enchimento_glicerina'
    ],
    'VÁLVULAS GLOBO': [
      'vias', 'tipo_construcao', 'classe_pressao', 'diametro_nominal',
      'tipo_conexoes', 'material_corpo', 'tipo_atuador', 'posicionador'
    ],
    'VÁLVULAS CRIOGÊNICAS': [
      'vias', 'tipo_construcao', 'classe_pressao', 'diametro_nominal',
      'tipo_conexoes', 'material_corpo', 'tipo_assento'
    ],
    'REGULADORES': [],
    'ANEL ORING': ['diametro_interno', 'secao', 'material'],
    'PARAFUSOS': ['cabeca', 'comprimento', 'rosca', 'material', 'diametro']
  }
};

