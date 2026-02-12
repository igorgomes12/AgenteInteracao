import json
import os
from src.config.constants import DATA_DIR, MAPPING_FILE
from src.domain.extractors import (
    ProductExtractor, AssetExtractor, AttributeExtractor,
    FuelExtractor, QuantityExtractor
)
from src.domain.ai_service import AIService


class MappingLayer:
    """
    Camada de mapeamento responsável por extrair informações estruturadas
    de prompts em linguagem natural
    
    Suporta dois modos:
    1. IA (Google Gemini) - quando API key configurada
    2. Extractors (regex/patterns) - fallback
    """
    
    def __init__(self, project_id=None, location=None, api_key=None):
        self.project_id = project_id
        self.location = location
        self.mapping = self._load_mapping()
        self._initialize_extractors()
        self._initialize_ai_service(api_key)
    
    def _load_mapping(self):
        """Carrega o arquivo de mapeamento de termos"""
        try:
            path = os.path.join(
                os.path.dirname(__file__), '..', '..', 
                DATA_DIR, MAPPING_FILE
            )
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️  Arquivo {MAPPING_FILE} não encontrado. Usando mapeamento padrão.")
            return {"produtos": {}, "operacoes": {}, "atributos": {}, "bens": {}}
    
    def _initialize_extractors(self):
        """Inicializa os extratores de informação (fallback)"""
        self.product_extractor = ProductExtractor(self.mapping)
        self.asset_extractor = AssetExtractor(self.mapping)
        self.attribute_extractor = AttributeExtractor(self.mapping)
        self.fuel_extractor = FuelExtractor()
        self.quantity_extractor = QuantityExtractor()
    
    def _initialize_ai_service(self, api_key=None):
        """Inicializa serviço de IA (Groq, Gemini, etc)"""
        self.ai_service = AIService(api_key=api_key)

    def _build_search_data(self, product, asset, attributes, fuel, quantity):
        """Constrói o dicionário de dados de busca"""
        data = {}
        
        if product:
            data["produto_nome"] = product
        if asset:
            data["bem_nome"] = asset
        if 'pagamento_atrasado' in attributes:
            data["pagamento_atrasado"] = True
        if 'tipo_veiculo' in attributes:
            data["tipo_veiculo"] = attributes['tipo_veiculo'].get('valor')
        if 'marca' in attributes:
            data["marca"] = attributes['marca'].get('valor')
        if fuel:
            data["combustivel"] = fuel
        if quantity:
            data["numero_registros_solicitado"] = quantity
        
        return data
    
    def _build_context(self, prompt, product, asset, attributes, quantity):
        """Constrói o contexto para debug"""
        return {
            "prompt_original": prompt,
            "produto_identificado": product,
            "bem_identificado": asset,
            "atributos_identificados": list(attributes.keys()),
            "quantidade_solicitada": quantity
        }

    def extrair_filtros_e_intencao(self, prompt):
        """
        Extrai informações do prompt para busca usando IA ou extractors
        
        Tenta usar IA (Groq/Gemini) primeiro, se não disponível usa extractors
        
        Args:
            prompt: Texto em linguagem natural do usuário
            
        Returns:
            dict: {
                "operacao": "search",
                "dados": {...},
                "contexto": {...}
            }
        """
        # Tenta usar IA primeiro (quando API key configurada)
        if self.ai_service.is_available():
            ai_result = self.ai_service.extract_intent_and_filters(prompt)
            if ai_result:
                return ai_result
        
        # Fallback: usa extractors baseados em regex
        return self._extract_using_patterns(prompt)
    
    def _extract_using_patterns(self, prompt):
        """Extrai informações usando extractors baseados em regex/patterns"""
        # Extrai informações usando extratores especializados
        product = self.product_extractor.extract(prompt)
        asset = self.asset_extractor.extract(prompt)
        attributes = self.attribute_extractor.extract(prompt)
        fuel = self.fuel_extractor.extract(prompt)
        quantity = self.quantity_extractor.extract(prompt)
        
        # Constrói resposta estruturada
        return {
            "operacao": "search",
            "dados": self._build_search_data(product, asset, attributes, fuel, quantity),
            "contexto": self._build_context(prompt, product, asset, attributes, quantity)
        }
    
    def normalizar_solicitacao(self, prompt):
        """Método legado - mantido para compatibilidade"""
        extraction = self.extrair_filtros_e_intencao(prompt)
        return extraction.get("dados", {})