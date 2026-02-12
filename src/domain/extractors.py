"""
Extratores de informações do prompt do usuário
Responsabilidade única: extrair dados específicos
"""
import re
from src.config.constants import (
    VEHICLE_BRANDS, FUEL_TYPES, DELAY_KEYWORDS,
    VEHICLE_TYPE_LIGHT, VEHICLE_TYPE_HEAVY, QUANTITY_PATTERNS
)


class ProductExtractor:
    """Extrai informações de produto do prompt"""
    
    def __init__(self, mapping):
        self.mapping = mapping
    
    def extract(self, prompt):
        """Identifica o produto mencionado no prompt"""
        prompt_lower = prompt.lower()
        
        for product_name, config in self.mapping.get("produtos", {}).items():
            alternative_names = config.get("nomes_alternativos", [])
            if any(name in prompt_lower for name in alternative_names):
                return product_name
        
        return None


class AssetExtractor:
    """Extrai informações de bem (asset) do prompt"""
    
    def __init__(self, mapping):
        self.mapping = mapping
    
    def extract(self, prompt):
        """Identifica o bem mencionado no prompt"""
        prompt_lower = prompt.lower()
        
        for asset_name, config in self.mapping.get("bens", {}).items():
            synonyms = config.get("sinonimos", [])
            if any(syn in prompt_lower for syn in synonyms):
                return asset_name
        
        return None


class AttributeExtractor:
    """Extrai atributos mencionados no prompt"""
    
    def __init__(self, mapping):
        self.mapping = mapping
    
    def extract(self, prompt):
        """Extrai todos os atributos mencionados"""
        prompt_lower = prompt.lower()
        attributes = {}
        
        # Atributos do mapeamento
        for attribute, config in self.mapping.get("atributos", {}).items():
            synonyms = config.get("sinonimos", [])
            if any(syn in prompt_lower for syn in synonyms):
                attributes[attribute] = {
                    "mencionado": True,
                    "tipo": config.get("tipo")
                }
        
        # Detecção de atraso
        if any(word in prompt_lower for word in DELAY_KEYWORDS):
            attributes['pagamento_atrasado'] = {
                "mencionado": True,
                "tipo": "boolean"
            }
        
        # Tipo de veículo
        vehicle_type = self._extract_vehicle_type(prompt_lower)
        if vehicle_type:
            attributes['tipo_veiculo'] = {
                "mencionado": True,
                "valor": vehicle_type
            }
        
        # Marca do veículo
        brand = self._extract_brand(prompt_lower)
        if brand:
            attributes['marca'] = {
                "mencionado": True,
                "valor": brand
            }
        
        return attributes
    
    def _extract_vehicle_type(self, prompt_lower):
        """Extrai tipo de veículo"""
        if any(word in prompt_lower for word in VEHICLE_TYPE_LIGHT):
            return "leve"
        if any(word in prompt_lower for word in VEHICLE_TYPE_HEAVY):
            return "pesado"
        return None
    
    def _extract_brand(self, prompt_lower):
        """Extrai marca do veículo"""
        for brand in VEHICLE_BRANDS:
            if brand in prompt_lower:
                return brand
        return None


class FuelExtractor:
    """Extrai tipo de combustível do prompt"""
    
    @staticmethod
    def extract(prompt):
        """Identifica o tipo de combustível mencionado"""
        prompt_lower = prompt.lower()
        
        for fuel_type, terms in FUEL_TYPES.items():
            if any(term in prompt_lower for term in terms):
                return fuel_type.capitalize() if fuel_type != 'diesel' else 'Diesel'
        
        return None


class QuantityExtractor:
    """Extrai quantidade solicitada do prompt"""
    
    @staticmethod
    def extract(prompt):
        """Extrai quantidade usando padrões regex"""
        for pattern in QUANTITY_PATTERNS:
            match = re.search(pattern, prompt.lower())
            if match:
                return int(match.group(1))
        
        return None
