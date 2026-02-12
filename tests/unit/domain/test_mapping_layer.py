"""
Testes unitários para MappingLayer
"""
import pytest
from src.domain.mapping_layer import MappingLayer


class TestMappingLayer:
    """Testes para a camada de mapeamento"""
    
    @pytest.fixture
    def mapping(self):
        """Fixture que cria uma instância do MappingLayer"""
        return MappingLayer(project_id="test-project", location="us-central1")
    
    def test_identificar_produto_cdc(self, mapping):
        """Testa identificação do produto CDC"""
        prompt = "Buscar contratos CDC"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["produto_nome"] == "CDC"
    
    def test_identificar_bem_veiculo(self, mapping):
        """Testa identificação de veículo como bem"""
        prompt = "Buscar financiamento de veículos"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["bem_nome"] == "Veiculo"
    
    def test_identificar_tipo_veiculo_leve(self, mapping):
        """Testa identificação de veículo leve"""
        prompt = "Buscar veículos leves"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["tipo_veiculo"] == "leve"
    
    def test_identificar_tipo_veiculo_pesado(self, mapping):
        """Testa identificação de veículo pesado"""
        prompt = "Buscar veículos pesados"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["tipo_veiculo"] == "pesado"
    
    def test_identificar_combustivel_flex(self, mapping):
        """Testa identificação de combustível flex"""
        prompt = "Buscar veículos flex"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["combustivel"] == "Flex"
    
    def test_identificar_combustivel_diesel(self, mapping):
        """Testa identificação de combustível diesel"""
        prompt = "Buscar veículos diesel"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["combustivel"] == "Diesel"
    
    def test_identificar_combustivel_hibrido(self, mapping):
        """Testa identificação de combustível híbrido"""
        prompt = "Buscar veículos híbridos"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["combustivel"] == "Híbrido"
    
    def test_identificar_pagamento_atrasado(self, mapping):
        """Testa identificação de pagamento atrasado"""
        prompt = "Buscar contratos em atraso"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["pagamento_atrasado"] is True
    
    def test_identificar_marca_chevrolet(self, mapping):
        """Testa identificação da marca Chevrolet"""
        prompt = "Buscar veículos da marca Chevrolet"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["marca"] == "chevrolet"
    
    def test_identificar_marca_volkswagen(self, mapping):
        """Testa identificação da marca Volkswagen"""
        prompt = "Buscar veículos Volkswagen"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["marca"] == "volkswagen"
    
    def test_extrair_quantidade_5_itens(self, mapping):
        """Testa extração de quantidade - 5 itens"""
        prompt = "Preciso de 5 itens de CDC"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["numero_registros_solicitado"] == 5
    
    def test_extrair_quantidade_10_registros(self, mapping):
        """Testa extração de quantidade - 10 registros"""
        prompt = "Mostrar 10 registros de veículos"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["numero_registros_solicitado"] == 10
    
    def test_prompt_completo_multiplos_filtros(self, mapping):
        """Testa prompt com múltiplos filtros"""
        prompt = "Preciso de 5 itens em CDC, com veículos leves, financiamento em atraso da marca Chevrolet"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["dados"]["produto_nome"] == "CDC"
        assert resultado["dados"]["tipo_veiculo"] == "leve"
        assert resultado["dados"]["pagamento_atrasado"] is True
        assert resultado["dados"]["marca"] == "chevrolet"
        assert resultado["dados"]["numero_registros_solicitado"] == 5
    
    def test_operacao_sempre_search(self, mapping):
        """Testa que a operação sempre retorna search"""
        prompt = "Qualquer prompt aqui"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert resultado["operacao"] == "search"
    
    def test_contexto_presente(self, mapping):
        """Testa que o contexto é retornado"""
        prompt = "Buscar CDC"
        resultado = mapping.extrair_filtros_e_intencao(prompt)
        
        assert "contexto" in resultado
        assert resultado["contexto"]["prompt_original"] == prompt
