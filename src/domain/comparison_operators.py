"""
Módulo para processar operadores de comparação em consultas
"""
import re
from typing import Any, Tuple, Optional


class ComparisonOperator:
    """Classe para processar e aplicar operadores de comparação"""
    
    OPERATORS = {
        '>=': lambda a, b: a >= b,
        '<=': lambda a, b: a <= b,
        '>': lambda a, b: a > b,
        '<': lambda a, b: a < b,
        '=': lambda a, b: a == b,
        '!=': lambda a, b: a != b,
    }
    
    @staticmethod
    def parse_value(value: str) -> Tuple[str, Any]:
        """
        Extrai o operador e o valor de uma string
        
        Args:
            value: String no formato "OPERADOR VALOR" (ex: ">= 50000", "< 2.0")
            
        Returns:
            Tupla (operador, valor_convertido)
            
        Examples:
            >>> ComparisonOperator.parse_value(">= 50000")
            ('>=', 50000.0)
            >>> ComparisonOperator.parse_value("< 2.0")
            ('<', 2.0)
            >>> ComparisonOperator.parse_value("= Pesado")
            ('=', 'Pesado')
        """
        # Regex para capturar operador e valor
        pattern = r'^\s*(>=|<=|>|<|=|!=)\s*(.+)$'
        match = re.match(pattern, str(value))
        
        if not match:
            # Se não tem operador, assume igualdade
            return '=', ComparisonOperator._convert_value(value)
        
        operator = match.group(1)
        raw_value = match.group(2).strip()
        converted_value = ComparisonOperator._convert_value(raw_value)
        
        return operator, converted_value
    
    @staticmethod
    def _convert_value(value: str) -> Any:
        """Converte string para o tipo apropriado (int, float ou string)"""
        value = str(value).strip()
        
        # Tenta converter para número
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            # Se não for número, retorna como string
            return value
    
    @staticmethod
    def compare(field_value: Any, operator: str, compare_value: Any) -> bool:
        """
        Compara dois valores usando o operador especificado
        
        Args:
            field_value: Valor do campo no registro
            operator: Operador de comparação (>=, >, <, <=, =, !=)
            compare_value: Valor para comparar
            
        Returns:
            True se a comparação for verdadeira, False caso contrário
        """
        if operator not in ComparisonOperator.OPERATORS:
            raise ValueError(f"Operador inválido: {operator}")
        
        # Converte ambos os valores para o mesmo tipo se possível
        try:
            if isinstance(compare_value, (int, float)) and isinstance(field_value, (int, float)):
                field_value = float(field_value)
                compare_value = float(compare_value)
        except (ValueError, TypeError):
            pass
        
        comparison_func = ComparisonOperator.OPERATORS[operator]
        return comparison_func(field_value, compare_value)
    
    @staticmethod
    def apply_filter(record: dict, field_path: str, filter_value: str) -> bool:
        """
        Aplica um filtro com operador a um registro
        
        Args:
            record: Dicionário com os dados do registro
            field_path: Caminho do campo (ex: "valor_financiado" ou "veiculo.tipo")
            filter_value: Valor do filtro com operador (ex: ">= 50000")
            
        Returns:
            True se o registro passa no filtro, False caso contrário
        """
        # Navega pelo caminho do campo (suporta campos aninhados)
        field_value = record
        for key in field_path.split('.'):
            if isinstance(field_value, dict) and key in field_value:
                field_value = field_value[key]
            else:
                return False
        
        # Parse do operador e valor
        operator, compare_value = ComparisonOperator.parse_value(filter_value)
        
        # Aplica a comparação
        return ComparisonOperator.compare(field_value, operator, compare_value)


def filter_contracts(contracts: list, filters: dict) -> list:
    """
    Filtra uma lista de contratos usando múltiplos filtros com operadores
    
    Args:
        contracts: Lista de contratos
        filters: Dicionário com filtros (ex: {"valor_financiado": ">= 50000", "dias_atraso": "> 15"})
        
    Returns:
        Lista de contratos que passam em todos os filtros
        
    Example:
        >>> contracts = [{"valor_financiado": 60000, "dias_atraso": 20}, ...]
        >>> filters = {"valor_financiado": ">= 50000", "dias_atraso": "> 15"}
        >>> filtered = filter_contracts(contracts, filters)
    """
    result = []
    
    for contract in contracts:
        # Verifica se o contrato passa em todos os filtros
        passes_all_filters = True
        
        for field_path, filter_value in filters.items():
            if not ComparisonOperator.apply_filter(contract, field_path, filter_value):
                passes_all_filters = False
                break
        
        if passes_all_filters:
            result.append(contract)
    
    return result
