// Copied from project root app.js to serve correctly via Nginx static root
// See original at ../app.js
// Application Data
const appData = {
  "empresa": {
    "nome": "QUALITEC COMERCIO E SERVICOS DE INSTRUMENTOS DE MEDICAO LTDA",
    "nomeFantasia": "QUALITEC - INSTRUMENTOS DE MEDICAO", 
    "cnpj": "09.117.117/0001-24",
    "endereco": "Rua Fazenda Monte Alegre, 367, Jaraguá, São Paulo-SP",
    "telefone": "(11) 3902-3032",
    "email": "vendas@qualitecinstrumentos.com.br"
  },
  "categorias": [
    {
      "id": "transmissores",
      "nome": "Transmissores de Pressão",
      "descricao": "Instrumentos eletrônicos para medição e transmissão de pressão"
    },
    {
      "id": "valvulas",
      "nome": "Válvulas de Segurança", 
      "descricao": "Dispositivos de segurança para alívio de pressão"
    },
    {
      "id": "reguladores",
      "nome": "Reguladores de Pressão",
      "descricao": "Equipamentos para controle e regulagem de pressão"
    },
    {
      "id": "manometros", 
      "nome": "Manômetros",
      "descricao": "Instrumentos para indicação local de pressão"
    },
    {
      "id": "instrumentacao",
      "nome": "Instrumentação Geral",
      "descricao": "Diversos instrumentos para medição industrial"
    }
  ],
  "produtos": [
    {"id":"tp001","nome":"Transmissor de Pressão TP-3051","categoria":"transmissores","preco":"R$ 2.890,00","descricao":"Transmissor de pressão diferencial com célula capacitiva e protocolo HART","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=TP-3051","especificacoes":{"faixaPressao":"0 a 2.068 kPa (0 a 21 kgf/cm²)","exatidao":"±0,075% do span","saida":"4-20 mA + HART","alimentacao":"12-45 VCC","protecao":"IP67","material":"Aço Inoxidável 316L","conexao":"1/2 NPT","temperatura":"-40°C a +85°C","certificacao":"Ex ia IIC T6"},"aplicacao":"Petroquímica, Siderurgia, Papel e Celulose","material":"Aco Inoxidavel","tipoConexao":"NPT","tags":["diferencial","hart","intrinseco"]},
    {"id":"tp002","nome":"Transmissor de Pressão Absoluta TP-3051A","categoria":"transmissores","preco":"R$ 3.150,00","descricao":"Transmissor de pressão absoluta para medição de vácuo e baixas pressões","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=TP-3051A","especificacoes":{"faixaPressao":"0 a 37,4 kPa abs (0 a 3814 mmH2O)","exatidao":"±0,1% do span","saida":"4-20 mA + HART","alimentacao":"12-45 VCC","protecao":"IP67","material":"Aço Inoxidável 316L","conexao":"1/4 NPT","temperatura":"-40°C a +85°C","certificacao":"Ex d IIC T6"},"aplicacao":"Farmacêutica, Alimentícia, Química","material":"Aco Inoxidavel","tipoConexao":"NPT","tags":["absoluta","vacuo","baixa pressao"]},
    {"id":"vs001","nome":"Válvula de Segurança VSA-110","categoria":"valvulas","preco":"R$ 1.450,00","descricao":"Válvula de segurança e alívio com ação de mola para proteção de vasos","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=VSA-110","especificacoes":{"faixaPressao":"0,25 a 25 bar","diametro":"1/2\" a 4\"","material":"Ferro Nodular GGG40","conexao":"Rosca BSP ou Flangeado","temperatura":"-10°C a +210°C","normas":"ASME VIII, NR-13","acabamento":"Corpo pintado","vedacao":"Metal-Metal","atuacao":"Ação de mola"},"aplicacao":"Caldeiras, Vasos de Pressão, Compressores","material":"Ferro Nodular","tipoConexao":"BSP","tags":["seguranca","alivio","mola"]},
    {"id":"vs002","nome":"Válvula de Segurança VSA-316","categoria":"valvulas","preco":"R$ 2.890,00","descricao":"Válvula de segurança em aço inoxidável para aplicações críticas","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=VSA-316","especificacoes":{"faixaPressao":"1 a 50 bar","diametro":"3/4\" a 6\"","material":"Aço Inoxidável 316","conexao":"Flangeado ANSI 150#","temperatura":"-196°C a +450°C","normas":"ASME VIII, API 526","acabamento":"Polido","vedacao":"Metal-Metal","atuacao":"Ação de mola balanceada"},"aplicacao":"Petroquímica, Farmacêutica, Criogenia","material":"Aco Inoxidavel","tipoConexao":"Flangeado","tags":["criogenico","alta pressao","sanitario"]},
    {"id":"rp001","nome":"Regulador de Pressão RP-2000","categoria":"reguladores","preco":"R$ 890,00","descricao":"Regulador de pressão tipo diafragma para gases industriais","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=RP-2000","especificacoes":{"pressaoEntrada":"0 a 200 bar","pressaoSaida":"0 a 16 bar","capacidade":"50 Nm³/h","material":"Latão Cromado","conexao":"3/8 NPT","temperatura":"-20°C a +80°C","tipoRegulador":"Diafragma","precisao":"±2% da pressão ajustada","manometros":"Entrada e Saída"},"aplicacao":"Ar Comprimido, Nitrogênio, Argônio","material":"Latao","tipoConexao":"NPT","tags":["diafragma","gases inertes","ar comprimido"]},
    {"id":"rp002","nome":"Regulador de Pressão RP-5000 Inox","categoria":"reguladores","preco":"R$ 1.650,00","descricao":"Regulador de pressão em aço inoxidável para alta pureza","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=RP-5000","especificacoes":{"pressaoEntrada":"0 a 300 bar","pressaoSaida":"0 a 50 bar","capacidade":"100 Nm³/h","material":"Aço Inoxidável 316","conexao":"1/2 NPT ou VCR","temperatura":"-40°C a +200°C","tipoRegulador":"Pistão balanceado","precisao":"±1% da pressão ajustada","manometros":"Glycerin filled"},"aplicacao":"Semicondutores, Farmacêutica, Laboratórios","material":"Aco Inoxidavel","tipoConexao":"NPT","tags":["alta pureza","laboratorio","pistao"]},
    {"id":"mn001","nome":"Manômetro MN-100 Glicerina","categoria":"manometros","preco":"R$ 125,00","descricao":"Manômetro com glicerina para aplicações com vibração","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=MN-100","especificacoes":{"faixaPressao":"0 a 10 bar","diametro":"100 mm","classe":"1.6 (EN 837-1)","material":"Aço Inoxidável 316","conexao":"1/2 BSP inferior","temperatura":"-10°C a +60°C","enchimento":"Glicerina USP","mostrador":"Fundo branco, números pretos","ponteiro":"Aço balanceado"},"aplicacao":"Compressores, Bombas, Sistemas Hidráulicos","material":"Aco Inoxidavel","tipoConexao":"BSP","tags":["glicerina","vibracao","inox"]},
    {"id":"mn002","nome":"Manômetro Digital MD-3000","categoria":"manometros","preco":"R$ 450,00","descricao":"Manômetro digital com display LCD e bateria de longa duração","imagem":"https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=MD-3000","especificacoes":{"faixaPressao":"0 a 100 bar","exatidao":"±0,25% F.S.","display":"LCD 5 dígitos","alimentacao":"Bateria 9V (2 anos)","conexao":"1/4 NPT inferior","temperatura":"-10°C a +50°C","unidades":"bar, psi, kPa, MPa","material":"ABS + Inox 316","protecao":"IP65"},"aplicacao":"Calibração, Testes, Medição Portátil","material":"ABS Plastico","tipoConexao":"NPT","tags":["digital","portatil","bateria"]}
  ],
  "filtros": {"faixasPressao":["0-10 bar","0-25 bar","0-50 bar","0-100 bar","0-200 bar","0-300 bar"],"materiais":["Aco Inoxidavel","Ferro Nodular","Latao","ABS Plastico"],"tiposConexao":["NPT","BSP","Flangeado","VCR"],"aplicacoes":["Petroquimica","Farmaceutica","Alimenticia","Siderurgia","Laboratorios","Compressores"]}
};

// Remainder of logic is identical to root app.js
let currentUser = null; let cart = []; let history = []; let filteredProducts = [...appData.produtos];
const loginSection = document.getElementById('loginSection');
const catalogSection = document.getElementById('catalogSection');
const cartSection = document.getElementById('cartSection');
const historySection = document.getElementById('historySection');
const loginForm = document.getElementById('loginForm');
const cnpjInput = document.getElementById('cnpj');
const nomeUserInput = document.getElementById('nomeUser');
const catalogoBtn = document.getElementById('catalogoBtn');
const carrinhoBtn = document.getElementById('carrinhoBtn');
const historicoBtn = document.getElementById('historicoBtn');
const logoutBtn = document.getElementById('logoutBtn');
const headerNav = document.querySelector('.header__nav');
const userInfo = document.getElementById('userInfo');
const userName = document.getElementById('userName');
const userCnpj = document.getElementById('userCnpj');
const carrinhoCount = document.getElementById('carrinhoCount');
const productsGrid = document.getElementById('productsGrid');
const searchInput = document.getElementById('searchInput');
const categoryFilters = document.getElementById('categoryFilters');
const pressureFilter = document.getElementById('pressureFilter');
const materialFilter = document.getElementById('materialFilter');
const conexaoFilter = document.getElementById('conexaoFilter');
const clearFiltersBtn = document.getElementById('clearFilters');
const cartItems = document.getElementById('cartItems');
const proposalName = document.getElementById('proposalName');
const downloadPdfBtn = document.getElementById('downloadPdfBtn');
const sendEmailBtn = document.getElementById('sendEmailBtn');
const historyList = document.getElementById('historyList');
const historySearch = document.getElementById('historySearch');
const historyActionFilter = document.getElementById('historyActionFilter');
const historyFrom = document.getElementById('historyFrom');
const historyTo = document.getElementById('historyTo');
const historyPrev = document.getElementById('historyPrev');
const historyNext = document.getElementById('historyNext');
const historyPageInfo = document.getElementById('historyPageInfo');
const productModal = document.getElementById('productModal');
const modalTitle = document.getElementById('modalTitle');
const modalBody = document.getElementById('modalBody');
const closeModal = document.getElementById('closeModal');
const closeModalBtn = document.getElementById('closeModalBtn');
const addToCartFromModal = document.getElementById('addToCartFromModal');
const emailModal = document.getElementById('emailModal');
const closeEmailModal = document.getElementById('closeEmailModal');
const cancelEmail = document.getElementById('cancelEmail');
const confirmEmail = document.getElementById('confirmEmail');
const emailToInput = document.getElementById('emailTo');
const toast = document.getElementById('toast');
const toastMessage = document.getElementById('toastMessage');
function escapeHTML(str){return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;').replace(/`/g,'&#96;');}
function formatCNPJ(value){return value.replace(/\D/g,'').replace(/(\d{2})(\d)/,'$1.$2').replace(/(\d{3})(\d)/,'$1.$2').replace(/(\d{3})(\d)/,'$1/$2').replace(/(\d{4})(\d{1,2})/,'$1-$2').replace(/(-\d{2})\d+?$/,'$1');}
function validateCNPJ(cnpj){const clean=cnpj.replace(/\D/g,'');return clean.length===14;}
function showToast(message,isError=false){toastMessage.textContent=message;toast.classList.remove('hidden','error');if(isError){toast.classList.add('error');}setTimeout(()=>{toast.classList.add('hidden');},3000);}
function getCurrentDateTime(){return new Date().toLocaleString('pt-BR');}
function showSection(section){[loginSection,catalogSection,cartSection,historySection].forEach(s=>s.classList.add('hidden'));section.classList.remove('hidden');if(section===historySection){initHistoryControls();renderHistory();}}
function updateUserInfo(){if(currentUser){userName.textContent=currentUser.nome;userCnpj.textContent=currentUser.cnpj;userInfo.style.display='flex';if(headerNav) headerNav.style.display='flex';}else{userInfo.style.display='none';if(headerNav) headerNav.style.display='none';}}
function updateCartCount(){carrinhoCount.textContent=cart.length;}
function login(cnpj,nome){currentUser={cnpj,nome};updateUserInfo();showSection(catalogSection);showToast(`Bem-vindo, ${nome}!`);try{fetch('/api/users',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj,nome})}).catch(()=>{});}catch(e){} initializeCatalog();}
function logout(){currentUser=null;cart=[];history=[];updateUserInfo();updateCartCount();showSection(loginSection);showToast('Logout realizado com sucesso!');if(headerNav) headerNav.style.display='none';}
function initializeCatalog(){renderProducts();setupFilters();}
function renderProducts(){productsGrid.innerHTML='';if(filteredProducts.length===0){productsGrid.innerHTML='<div class="empty-cart">Nenhum produto encontrado</div>';return;}filteredProducts.forEach(product=>{const card=document.createElement('div');card.className='product-card';card.innerHTML=`<div class="product-image"><img src="${escapeHTML(product.imagem)}" alt="${escapeHTML(product.nome)}" onerror="this.style.display='none'; this.parentNode.textContent=this.alt;"></div><div class="product-info"><h3 class="product-name">${escapeHTML(product.nome)}</h3><p class="product-description">${escapeHTML(product.descricao)}</p><div class="product-actions"><button class="btn btn--secondary btn--sm" onclick="showProductDetails('${product.id}')">Ver Detalhes</button><button class="btn btn--primary btn--sm" onclick="addToCart('${product.id}')">Adicionar</button></div></div>`;productsGrid.appendChild(card);});}
function setupFilters(){categoryFilters.innerHTML='';appData.categorias.forEach(c=>{const div=document.createElement('div');div.className='filter-checkbox';div.innerHTML=`<input type="checkbox" id="cat-${c.id}" value="${c.id}"><label for="cat-${c.id}">${c.nome}</label>`;categoryFilters.appendChild(div);});pressureFilter.innerHTML='<option value="">Todas</option>';appData.filtros.faixasPressao.forEach(f=>{const o=document.createElement('option');o.value=f;o.textContent=f;pressureFilter.appendChild(o);});materialFilter.innerHTML='<option value="">Todos</option>';appData.filtros.materiais.forEach(m=>{const o=document.createElement('option');o.value=m;o.textContent=m.replace('Aco','Aço').replace('Latao','Latão');materialFilter.appendChild(o);});conexaoFilter.innerHTML='<option value="">Todos</option>';appData.filtros.tiposConexao.forEach(t=>{const o=document.createElement('option');o.value=t;o.textContent=t;conexaoFilter.appendChild(o);});categoryFilters.addEventListener('change',applyFilters);pressureFilter.addEventListener('change',applyFilters);materialFilter.addEventListener('change',applyFilters);conexaoFilter.addEventListener('change',applyFilters);searchInput.addEventListener('input',applyFilters);clearFiltersBtn.addEventListener('click',clearFilters);} 
function applyFilters(){const term=searchInput.value.toLowerCase();const cats=Array.from(categoryFilters.querySelectorAll('input:checked')).map(cb=>cb.value);const selMat=materialFilter.value;const selConn=conexaoFilter.value;filteredProducts=appData.produtos.filter(p=>{const mSearch=p.nome.toLowerCase().includes(term)||p.descricao.toLowerCase().includes(term);const mCat=cats.length===0||cats.includes(p.categoria);const mMat=!selMat||p.material===selMat;const mConn=!selConn||p.tipoConexao===selConn;return mSearch&&mCat&&mMat&&mConn;});renderProducts();}
function clearFilters(){searchInput.value='';categoryFilters.querySelectorAll('input').forEach(cb=>cb.checked=false);pressureFilter.value='';materialFilter.value='';conexaoFilter.value='';filteredProducts=[...appData.produtos];renderProducts();}
function showProductDetails(id){const product=appData.produtos.find(p=>p.id===id);if(!product) return;modalTitle.textContent=product.nome;modalBody.innerHTML=`<div class="product-details"><div class="product-image"><img src="${escapeHTML(product.imagem)}" alt="${escapeHTML(product.nome)}" onerror="this.style.display='none'; this.parentNode.textContent=this.alt;"></div><p><strong>Descrição:</strong> ${escapeHTML(product.descricao)}</p><p><strong>Aplicação:</strong> ${escapeHTML(product.aplicacao)}</p><div class="product-specs"><h4>Especificações Técnicas</h4><div class="specs-grid">${Object.entries(product.especificacoes).map(([k,v])=>`<div class="spec-item"><span class="spec-label">${escapeHTML(k.replace(/([A-Z])/g,' $1').trim())}</span><span class="spec-value">${escapeHTML(v)}</span></div>`).join('')}</div></div></div>`;addToCartFromModal.onclick=()=>{addToCart(id);closeProductModal();};productModal.classList.remove('hidden');}
function closeProductModal(){productModal.classList.add('hidden');}
function addToCart(id){const p=appData.produtos.find(p=>p.id===id);if(!p) return;if(cart.find(i=>i.id===id)){showToast('Produto já está no carrinho!',true);return;}cart.push(p);updateCartCount();showToast('Produto adicionado ao carrinho!');}
function removeFromCart(id){cart=cart.filter(i=>i.id!==id);updateCartCount();renderCart();showToast('Produto removido do carrinho!');}
function renderCart(){if(cart.length===0){cartItems.innerHTML='<div class="empty-cart">Carrinho vazio</div>';return;}cartItems.innerHTML=cart.map(p=>`<div class="cart-item"><div class="cart-item-info"><h4>${p.nome}</h4><p>${p.descricao}</p></div><button class="remove-item" onclick="removeFromCart('${p.id}')">Remover</button></div>`).join('');}
function downloadPDF(){const name=proposalName.value.trim();if(!name){showToast('Por favor, insira um nome para a proposta!',true);return;}if(cart.length===0){showToast('Carrinho vazio!',true);return;}const produtosPayload=[...cart];history.push({id:Date.now(),nome:name,data:getCurrentDateTime(),pessoa:currentUser.nome,cnpj:currentUser.cnpj,acao:'download',produtos:produtosPayload});try{fetch('/api/history',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj:currentUser.cnpj,nome:name,pessoa:currentUser.nome,acao:'download',produtos:produtosPayload})}).then(async res=>{if(!res.ok){let msg='Falha ao salvar histórico no backend';try{const j=await res.json();if(j&&j.error) msg=j.error;}catch(e){} showToast(msg,true);}else{try{const pdfRes=await fetch('/api/proposal/pdf',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj:currentUser.cnpj,nome:name,pessoa:currentUser.nome,produtos:produtosPayload})});if(pdfRes.ok){const blob=await pdfRes.blob();const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`Proposta-${name.replace(/[^A-Za-z0-9._-]+/g,'_')}.pdf`;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(url);showToast('PDF gerado com sucesso!');}else{let msg='Falha ao gerar PDF';try{const j=await pdfRes.json();if(j&&j.error) msg=j.error;}catch(e){} showToast(msg,true);}}catch(err){showToast('Erro ao gerar PDF',true);} renderHistory();}}).catch(()=>{});}catch(e){}
  cart=[];proposalName.value='';updateCartCount();renderCart();}
function openEmailModal(){const name=proposalName.value.trim();if(!name){showToast('Por favor, insira um nome para a proposta!',true);return;}if(cart.length===0){showToast('Carrinho vazio!',true);return;}emailModal.classList.remove('hidden');}
function closeEmailModalFunc(){emailModal.classList.add('hidden');}
function sendEmail(){const name=proposalName.value.trim();const emailTo=emailToInput?emailToInput.value.trim():'';if(!emailTo||!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailTo)){showToast('Informe um e-mail válido!',true);return;}const produtosPayload=[...cart];history.push({id:Date.now(),nome:name,data:getCurrentDateTime(),pessoa:currentUser.nome,cnpj:currentUser.cnpj,acao:'email',produtos:produtosPayload});try{fetch('/api/history',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj:currentUser.cnpj,nome:name,pessoa:currentUser.nome,acao:'email',produtos:produtosPayload})}).then(async res=>{if(!res.ok){let msg='Falha ao salvar histórico no backend';try{const j=await res.json();if(j&&j.error) msg=j.error;}catch(e){} showToast(msg,true);}else{try{const mailRes=await fetch('/api/proposal/email',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj:currentUser.cnpj,nome:name,pessoa:currentUser.nome,produtos:produtosPayload,to:emailTo})});if(mailRes.ok){showToast('Email enviado com sucesso!');}else{let msg='Falha ao enviar email';try{const j=await mailRes.json();if(j&&j.error) msg=j.error;}catch(e){} showToast(msg,true);}}catch(err){showToast('Erro ao enviar email',true);} renderHistory();}}).catch(()=>{});}catch(e){}
  cart=[];proposalName.value='';updateCartCount();renderCart();closeEmailModalFunc();}
let historyPagination={limit:10,offset:0,total:0};
async function renderHistory(){const term=historySearch.value.toLowerCase();if(!currentUser){historyList.innerHTML='<div class="empty-cart">Faça login para ver o histórico</div>';return;}let items=[];try{const params=new URLSearchParams();params.set('cnpj',currentUser.cnpj);if(historyActionFilter.value) params.set('acao',historyActionFilter.value);if(historyFrom.value) params.set('from',historyFrom.value);if(historyTo.value) params.set('to',historyTo.value);if(term) params.set('q',term);params.set('limit',String(historyPagination.limit));params.set('offset',String(historyPagination.offset));const res=await fetch(`/api/history?${params.toString()}`);if(res.ok){const data=await res.json();items=data.items||[];historyPagination.total=data.total||items.length;historyPagination.limit=data.limit||historyPagination.limit;historyPagination.offset=data.offset||historyPagination.offset;const currentPage=Math.floor(historyPagination.offset/historyPagination.limit)+1;const totalPages=Math.max(1,Math.ceil(historyPagination.total/historyPagination.limit));historyPageInfo.textContent=`Página ${currentPage} de ${totalPages}`;historyPrev.disabled=historyPagination.offset<=0;historyNext.disabled=(historyPagination.offset+historyPagination.limit)>=historyPagination.total;}else{items=history.filter(i=>i.cnpj===currentUser.cnpj);}}catch(e){items=history.filter(i=>i.cnpj===currentUser.cnpj);}const filteredHistory=items;if(filteredHistory.length===0){historyList.innerHTML='<div class="empty-cart">Nenhuma proposta encontrada</div>';return;}historyList.innerHTML=filteredHistory.map(item=>{const safeTitle=escapeHTML(item.nome||'');const safePessoa=escapeHTML(item.pessoa||'');const safeDate=escapeHTML(item.created_at||item.data||'');const statusText=item.acao==='download'?'Download PDF':'Envio Email';const statusClass=item.acao==='download'?'status-download':'status-email';const buttonId=Number(item.id)||0;const produtosHTML=(item.produtos||[]).map(p=>`<div class="history-product">${escapeHTML(p&&p.nome?p.nome:'')}</div>`).join('');return `<div class="history-item"><div class="history-item-header"><div><div class="history-item-title">${safeTitle}</div><div class="history-item-meta">${safeDate} • ${safePessoa} • <span class="${statusClass}">${statusText}</span></div></div><div class="history-item-actions"><button class="btn btn--secondary btn--sm" onclick="redownloadPDF(${buttonId})">Download PDF</button></div></div><div class="history-item-products">${produtosHTML}</div></div>`}).join('');}
function initHistoryControls(){if(!historySearch||!historyActionFilter) return;historySearch.addEventListener('input',()=>{historyPagination.offset=0;renderHistory();});historyActionFilter.addEventListener('change',()=>{historyPagination.offset=0;renderHistory();});historyFrom.addEventListener('change',()=>{historyPagination.offset=0;renderHistory();});historyTo.addEventListener('change',()=>{historyPagination.offset=0;renderHistory();});historyPrev.addEventListener('click',()=>{historyPagination.offset=Math.max(0,historyPagination.offset-historyPagination.limit);renderHistory();});historyNext.addEventListener('click',()=>{historyPagination.offset=historyPagination.offset+historyPagination.limit;renderHistory();});}
function redownloadPDF(historyId){(async()=>{try{const res=await fetch(`/api/history/${historyId}`);let item=null;if(res.ok){item=await res.json();}else{const params=new URLSearchParams();if(currentUser&&currentUser.cnpj) params.set('cnpj',currentUser.cnpj);params.set('limit','50');params.set('offset','0');const listRes=await fetch(`/api/history?${params.toString()}`);if(listRes.ok){const data=await listRes.json();const items=Array.isArray(data.items)?data.items:[];item=items.find(it=>Number(it.id)===Number(historyId))||null;}if(!item){showToast('Falha ao obter item do histórico',true);return;}}const produtosPayload=Array.isArray(item.produtos)?item.produtos:[];const nomeProposta=item.nome||'Proposta';const pessoaResp=item.pessoa||'';const cnpjCliente=item.cnpj||'';const pdfRes=await fetch('/api/proposal/pdf',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cnpj:cnpjCliente,nome:nomeProposta,pessoa:pessoaResp,produtos:produtosPayload})});if(pdfRes.ok){const blob=await pdfRes.blob();const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`Proposta-${nomeProposta.replace(/[^A-Za-z0-9._-]+/g,'_')}.pdf`;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(url);showToast('PDF gerado novamente com sucesso!');}else{showToast('Falha ao gerar PDF novamente',true);}}catch(err){showToast('Erro ao gerar PDF novamente',true);}})();}
loginForm.addEventListener('submit',(e)=>{e.preventDefault();const cnpjValue=cnpjInput.value.trim();const nomeValue=nomeUserInput.value.trim();if(!validateCNPJ(cnpjValue)){showToast('CNPJ inválido!',true);return;}if(!nomeValue){showToast('Nome é obrigatório!',true);return;}login(cnpjValue,nomeValue);});
cnpjInput.addEventListener('input',(e)=>{e.target.value=formatCNPJ(e.target.value);});
catalogoBtn.addEventListener('click',()=>showSection(catalogSection));
carrinhoBtn.addEventListener('click',()=>{if(!currentUser) return;showSection(cartSection);renderCart();});
historicoBtn.addEventListener('click',()=>{if(!currentUser) return;showSection(historySection);renderHistory();});
logoutBtn.addEventListener('click',logout);
document.addEventListener("DOMContentLoaded", () => {
  const btnDownload = document.querySelector("#downloadPdfBtn");
  if (btnDownload) {
    btnDownload.addEventListener("click", async () => {
      const proposalName = document.querySelector("#proposalName").value.trim();
      const cart = JSON.parse(localStorage.getItem("cart") || "[]");

      if (!proposalName) {
        alert("Digite um nome para a proposta!");
        return;
      }

      try {
        const response = await fetch("/api/proposal/pdf", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ nome: proposalName, produtos: cart }),
        });

        if (!response.ok) {
          const err = await response.json();
          alert(`Erro: ${err.error || response.statusText}`);
          return;
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${proposalName}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
      } catch (err) {
        console.error(err);
        alert("Falha ao gerar PDF");
      }
    });
  }
});

sendEmailBtn.addEventListener('click',openEmailModal);
historySearch.addEventListener('input',renderHistory);
closeModal.addEventListener('click',closeProductModal);
closeModalBtn.addEventListener('click',closeProductModal);
closeEmailModal.addEventListener('click',closeEmailModalFunc);
cancelEmail.addEventListener('click',closeEmailModalFunc);
confirmEmail.addEventListener('click',sendEmail);
productModal.addEventListener('click',(e)=>{if(e.target===productModal){closeProductModal();}});
emailModal.addEventListener('click',(e)=>{if(e.target===emailModal){closeEmailModalFunc();}});
document.addEventListener('DOMContentLoaded',()=>{showSection(loginSection);updateUserInfo();updateCartCount();});


