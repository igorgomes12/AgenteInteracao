import json
import os
from src.config.constants import (
    SOURCE_CONTRACTS, SOURCE_LOCAL_DB, SOURCE_NOT_FOUND,
    CONTRACTS_FILE, DATA_DIR
)
from src.infrastructure.contract_filter import ContractFilter
from src.infrastructure.statistics_calculator import StatisticsCalculator


class RepositoryLayer:
    """
    Camada de repositório responsável por acesso e consulta de dados
    Foco em busca e filtragem de massas de dados mockados
    """
    
    def __init__(self, local_db_path):
        self.local_db_path = local_db_path
        self._initialize_database()

    def _initialize_database(self):
        """Cria o arquivo de banco de dados se não existir"""
        if not os.path.exists(self.local_db_path):
            with open(self.local_db_path, 'w', encoding='utf-8') as f:
                json.dump({"produto": []}, f, ensure_ascii=False, indent=2)

    def _read_database(self):
        """Lê o banco de dados local"""
        try:
            with open(self.local_db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"produto": []}

    def _save_database(self, data):
        """Salva os dados no banco local"""
        with open(self.local_db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def buscar_dados(self, filters):
        """
        Busca produtos no banco baseado nos filtros
        
        Args:
            filters: Dicionário com filtros de busca
            
        Returns:
            tuple: (lista_produtos, fonte)
        """
        # Primeiro tenta buscar contratos reais
        contracts = self._search_cdc_contracts(filters)
        if contracts:
            return contracts, SOURCE_CONTRACTS
        
        # Se não encontrar contratos, busca na estrutura de produtos
        local_data = self._search_local_database(filters)
        if local_data:
            return local_data, SOURCE_LOCAL_DB
        
        return [], SOURCE_NOT_FOUND

    def _search_cdc_contracts(self, filters):
        """Busca contratos CDC reais e retorna estatísticas agregadas"""
        try:
            contracts_path = os.path.join(DATA_DIR, CONTRACTS_FILE)
            
            if not os.path.exists(contracts_path):
                return []
            
            with open(contracts_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            contracts = data.get('contratos_cdc', [])
            if not contracts:
                return []
            
            # Aplica filtros usando ContractFilter
            filtered_contracts = ContractFilter.apply(contracts, filters)
            
            if not filtered_contracts:
                return []
            
            # Gera estatísticas usando StatisticsCalculator
            statistics = StatisticsCalculator.calculate(filtered_contracts, filters)
            return [statistics]
            
        except Exception as e:
            print(f"Erro ao buscar contratos CDC: {e}")
            return []
    
    def _search_local_database(self, filters):
        """
        Consulta o banco local com filtros dinâmicos
        Suporta busca por produto_nome e sinônimos
        """
        try:
            db = self._read_database()
            
            if not filters:
                return db.get('produto', [])
            
            product_name = filters.get('produto_nome', '').lower()
            if not product_name:
                return []
            
            found_products = []
            
            for product in db.get('produto', []):
                if self._matches_product(product, product_name):
                    found_products.append(product)
            
            return found_products
            
        except Exception as e:
            print(f"Erro ao consultar banco local: {e}")
            return []
    
    @staticmethod
    def _matches_product(product, search_name):
        """Verifica se o produto corresponde ao nome buscado"""
        # Busca por nome exato
        if product.get('produto_nome', '').lower() == search_name:
            return True
        
        # Busca por sinônimos
        synonyms = [s.lower() for s in product.get('sinonimos', [])]
        return search_name in synonyms
