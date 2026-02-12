"""
Testes unitários para o módulo de operadores de comparação
"""
import pytest
from src.domain.comparison_operators import ComparisonOperator, filter_contracts


class TestComparisonOperator:
    """Testes para a classe ComparisonOperator"""
    
    def test_parse_value_greater_than_or_equal(self):
        """Testa parsing de >= com número inteiro"""
        operator, value = ComparisonOperator.parse_value(">= 50000")
        assert operator == ">="
        assert value == 50000
    
    def test_parse_value_less_than(self):
        """Testa parsing de < com número decimal"""
        operator, value = ComparisonOperator.parse_value("< 2.0")
        assert operator == "<"
        assert value == 2.0
    
    def test_parse_value_equal_string(self):
        """Testa parsing de = com string"""
        operator, value = ComparisonOperator.parse_value("= Pesado")
        assert operator == "="
        assert value == "Pesado"
    
    def test_parse_value_not_equal(self):
        """Testa parsing de !="""
        operator, value = ComparisonOperator.parse_value("!= 0")
        assert operator == "!="
        assert value == 0
    
    def test_parse_value_without_operator(self):
        """Testa parsing sem operador (assume =)"""
        operator, value = ComparisonOperator.parse_value("50000")
        assert operator == "="
        assert value == 50000
    
    def test_compare_greater_than_or_equal_true(self):
        """Testa comparação >= verdadeira"""
        result = ComparisonOperator.compare(60000, ">=", 50000)
        assert result is True
    
    def test_compare_greater_than_or_equal_false(self):
        """Testa comparação >= falsa"""
        result = ComparisonOperator.compare(40000, ">=", 50000)
        assert result is False
    
    def test_compare_less_than_true(self):
        """Testa comparação < verdadeira"""
        result = ComparisonOperator.compare(1.5, "<", 2.0)
        assert result is True
    
    def test_compare_equal_string(self):
        """Testa comparação = com strings"""
        result = ComparisonOperator.compare("Pesado", "=", "Pesado")
        assert result is True
    
    def test_compare_not_equal(self):
        """Testa comparação !="""
        result = ComparisonOperator.compare(10, "!=", 0)
        assert result is True
    
    def test_apply_filter_simple_field(self):
        """Testa aplicação de filtro em campo simples"""
        record = {"valor_financiado": 60000, "dias_atraso": 10}
        result = ComparisonOperator.apply_filter(record, "valor_financiado", ">= 50000")
        assert result is True
    
    def test_apply_filter_nested_field(self):
        """Testa aplicação de filtro em campo aninhado"""
        record = {
            "veiculo": {
                "tipo": "Pesado",
                "valor_avaliado": 100000
            }
        }
        result = ComparisonOperator.apply_filter(record, "veiculo.tipo", "= Pesado")
        assert result is True
    
    def test_apply_filter_field_not_found(self):
        """Testa aplicação de filtro em campo inexistente"""
        record = {"valor_financiado": 60000}
        result = ComparisonOperator.apply_filter(record, "campo_inexistente", ">= 50000")
        assert result is False


class TestFilterContracts:
    """Testes para a função filter_contracts"""
    
    @pytest.fixture
    def sample_contracts(self):
        """Fixture com contratos de exemplo"""
        return [
            {
                "id_contrato": "CDC001",
                "valor_financiado": 60000,
                "dias_atraso": 10,
                "veiculo": {"tipo": "Leve", "valor_avaliado": 70000}
            },
            {
                "id_contrato": "CDC002",
                "valor_financiado": 40000,
                "dias_atraso": 0,
                "veiculo": {"tipo": "Leve", "valor_avaliado": 45000}
            },
            {
                "id_contrato": "CDC003",
                "valor_financiado": 120000,
                "dias_atraso": 45,
                "veiculo": {"tipo": "Pesado", "valor_avaliado": 135000}
            },
        ]
    
    def test_filter_single_condition(self, sample_contracts):
        """Testa filtro com uma única condição"""
        filters = {"valor_financiado": ">= 50000"}
        result = filter_contracts(sample_contracts, filters)
        assert len(result) == 2
        assert result[0]["id_contrato"] == "CDC001"
        assert result[1]["id_contrato"] == "CDC003"
    
    def test_filter_multiple_conditions(self, sample_contracts):
        """Testa filtro com múltiplas condições"""
        filters = {
            "valor_financiado": "> 50000",
            "dias_atraso": "> 20"
        }
        result = filter_contracts(sample_contracts, filters)
        assert len(result) == 1
        assert result[0]["id_contrato"] == "CDC003"
    
    def test_filter_nested_field(self, sample_contracts):
        """Testa filtro em campo aninhado"""
        filters = {"veiculo.tipo": "= Pesado"}
        result = filter_contracts(sample_contracts, filters)
        assert len(result) == 1
        assert result[0]["id_contrato"] == "CDC003"
    
    def test_filter_no_matches(self, sample_contracts):
        """Testa filtro sem resultados"""
        filters = {"valor_financiado": "> 200000"}
        result = filter_contracts(sample_contracts, filters)
        assert len(result) == 0
    
    def test_filter_all_match(self, sample_contracts):
        """Testa filtro que retorna todos os registros"""
        filters = {"valor_financiado": "> 0"}
        result = filter_contracts(sample_contracts, filters)
        assert len(result) == 3
