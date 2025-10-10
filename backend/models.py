"""
Pydantic models for request/response validation
"""
from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, EmailStr, Field, validator
import re


class UserCreate(BaseModel):
    """User creation schema"""
    cnpj: str = Field(..., min_length=14, max_length=18)
    nome: str = Field(..., min_length=1, max_length=255)
    password: Optional[str] = Field(None, min_length=8, max_length=128)
    role: Literal["admin", "sales", "viewer"] = "sales"
    
    @validator('cnpj')
    def validate_cnpj(cls, v):
        """Validate CNPJ format"""
        digits = re.sub(r'\D', '', v)
        if len(digits) != 14:
            raise ValueError('CNPJ deve ter 14 dígitos')
        return digits
    
    @validator('nome')
    def validate_nome(cls, v):
        """Validate name"""
        if not v or not v.strip():
            raise ValueError('Nome não pode ser vazio')
        return v.strip()


class UserLogin(BaseModel):
    """User login schema"""
    cnpj: str = Field(..., min_length=14, max_length=18)
    nome: str = Field(..., min_length=1, max_length=255)
    password: Optional[str] = Field(None, min_length=8, max_length=128)
    
    @validator('cnpj')
    def validate_cnpj(cls, v):
        digits = re.sub(r'\D', '', v)
        if len(digits) != 14:
            raise ValueError('CNPJ deve ter 14 dígitos')
        return digits


class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefresh(BaseModel):
    """Token refresh request"""
    refresh_token: str


class ProductItem(BaseModel):
    """Product item in proposal - flexible schema"""
    model_config = {'extra': 'allow'}  # Pydantic V2 syntax
    
    id: Optional[str] = None
    # Support both Portuguese and English field names
    nome: Optional[str] = Field(None, min_length=1, max_length=500)
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    descricao: Optional[str] = Field(None, max_length=2000)
    description: Optional[str] = Field(None, max_length=2000)
    pco: Optional[str] = None
    categoria: Optional[str] = None
    category: Optional[str] = None
    filters: Optional[dict] = None  # Technical specifications


class HistoryCreate(BaseModel):
    """History creation schema"""
    cnpj: str = Field(..., min_length=14, max_length=18)
    pessoa: str = Field(..., min_length=1, max_length=255)
    nome: str = Field(..., min_length=1, max_length=255)
    acao: Literal["download", "email"]
    produtos: List[ProductItem] = Field(..., max_items=100)
    
    @validator('cnpj')
    def validate_cnpj(cls, v):
        digits = re.sub(r'\D', '', v)
        if len(digits) != 14:
            raise ValueError('CNPJ inválido')
        return digits
    
    @validator('produtos')
    def validate_produtos(cls, v):
        if not v or len(v) == 0:
            raise ValueError('Pelo menos um produto é obrigatório')
        if len(v) > 100:
            raise ValueError('Máximo de 100 produtos por proposta')
        return v


class ProposalPDFRequest(BaseModel):
    """PDF generation request"""
    cnpj: str = Field(..., min_length=14, max_length=18)
    nome: str = Field(..., min_length=1, max_length=255)
    pessoa: str = Field(..., min_length=1, max_length=255)
    produtos: List[ProductItem] = Field(..., max_items=100)
    
    @validator('cnpj')
    def validate_cnpj(cls, v):
        digits = re.sub(r'\D', '', v)
        if len(digits) != 14:
            raise ValueError('CNPJ inválido')
        return digits


class ProposalEmailRequest(ProposalPDFRequest):
    """Email sending request"""
    to: EmailStr
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None


class TaskStatusResponse(BaseModel):
    """Celery task status response"""
    task_id: str
    status: str
    result: Optional[dict] = None
    error: Optional[str] = None


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: Literal["healthy", "degraded", "unhealthy"]
    timestamp: datetime
    version: str
    services: dict

