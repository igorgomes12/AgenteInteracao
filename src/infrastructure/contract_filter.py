"""
Filtro de contratos CDC
Responsabilidade única: aplicar filtros aos contratos
"""


class ContractFilter:
    """Aplica filtros a uma lista de contratos"""
    
    @staticmethod
    def apply(contracts, filters):
        """
        Aplica filtros aos contratos
        
        Args:
            contracts: Lista de contratos
            filters: Dicionário com filtros a aplicar
            
        Returns:
            list: Contratos filtrados
        """
        if not filters:
            return contracts
        
        result = contracts
        
        # Aplica cada filtro disponível
        result = ContractFilter._filter_by_fuel(result, filters.get('combustivel'))
        result = ContractFilter._filter_by_vehicle_type(result, filters.get('tipo_veiculo'))
        result = ContractFilter._filter_by_brand(result, filters.get('marca'))
        result = ContractFilter._filter_by_payment_delay(result, filters.get('pagamento_atrasado'))
        
        return result
    
    @staticmethod
    def _filter_by_fuel(contracts, fuel):
        """Filtra por tipo de combustível"""
        if not fuel:
            return contracts
        
        return [
            c for c in contracts 
            if c.get('veiculo', {}).get('combustivel', '').lower() == fuel.lower()
        ]
    
    @staticmethod
    def _filter_by_vehicle_type(contracts, vehicle_type):
        """Filtra por tipo de veículo"""
        if not vehicle_type:
            return contracts
        
        return [
            c for c in contracts 
            if c.get('veiculo', {}).get('tipo', '').lower() == vehicle_type.lower()
        ]
    
    @staticmethod
    def _filter_by_brand(contracts, brand):
        """Filtra por marca do veículo"""
        if not brand:
            return contracts
        
        return [
            c for c in contracts 
            if c.get('veiculo', {}).get('marca', '').lower() == brand.lower()
        ]
    
    @staticmethod
    def _filter_by_payment_delay(contracts, has_delay):
        """Filtra por status de pagamento atrasado"""
        if has_delay is None:
            return contracts
        
        return [
            c for c in contracts 
            if c.get('pagamento_atrasado', False) == has_delay
        ]
