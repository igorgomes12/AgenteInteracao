"""
Calculadora de estatísticas para contratos CDC
Responsabilidade única: calcular métricas agregadas
"""


class StatisticsCalculator:
    """Calcula estatísticas agregadas de contratos"""
    
    @staticmethod
    def calculate(contracts, filters=None):
        """
        Gera estatísticas agregadas dos contratos
        
        Args:
            contracts: Lista de contratos
            filters: Filtros aplicados (opcional)
            
        Returns:
            dict: Estatísticas calculadas
        """
        if not contracts:
            return {}
        
        total = len(contracts)
        first_contract = contracts[0]
        vehicle = first_contract.get('veiculo', {})
        
        stats = {
            "numero_registros": total,
            "produto": first_contract.get('produto', 'CDC'),
            "tipo_veiculo": vehicle.get('tipo', 'Leve'),
            "combustivel": vehicle.get('combustivel', 'Flex')
        }
        
        # Adiciona marca se foi filtrada
        if filters and filters.get('marca'):
            stats["marca"] = vehicle.get('marca', '')
        
        # Adiciona número solicitado se especificado
        if filters and filters.get('numero_registros_solicitado'):
            stats["numero_registros_solicitado"] = filters.get('numero_registros_solicitado')
        
        # Calcula estatísticas de atraso
        delay_stats = StatisticsCalculator._calculate_delay_stats(contracts)
        stats.update(delay_stats)
        
        return stats
    
    @staticmethod
    def _calculate_delay_stats(contracts):
        """Calcula estatísticas de atraso de pagamento"""
        delayed_contracts = [c for c in contracts if c.get('pagamento_atrasado', False)]
        total_delayed = len(delayed_contracts)
        total = len(contracts)
        
        if total_delayed == 0:
            return {
                "pagamento_atrasado": "não",
                "total_contratos_atrasados": 0
            }
        
        delay_days = [
            c.get('dias_atraso', 0) 
            for c in delayed_contracts 
            if c.get('dias_atraso', 0) > 0
        ]
        
        stats = {
            "pagamento_atrasado": "sim",
            "total_contratos_atrasados": total_delayed,
            "percentual_atraso": round((total_delayed / total) * 100, 2)
        }
        
        if delay_days:
            stats.update({
                "dias_em_atraso_min": min(delay_days),
                "dias_em_atraso_max": max(delay_days),
                "dias_em_atraso_medio": round(sum(delay_days) / len(delay_days), 2)
            })
        
        return stats
