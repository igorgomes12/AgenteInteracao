from src.domain.mapping_layer import MappingLayer
from src.infrastructure.repository_layer import RepositoryLayer
from src.domain.data_generator import DataGenerator
from src.config.constants import STATUS_SUCCESS, STATUS_NOT_FOUND


class InteractionAgent:
    """
    Agente principal que coordena o processamento de requisições
    Responsável por orquestrar as camadas de domínio e infraestrutura
    """
    
    def __init__(self, project_id=None, location=None, db_path=None, api_key=None):
        self.mapper = MappingLayer(project_id, location, api_key)
        self.repo = RepositoryLayer(db_path)
        self.generator = DataGenerator(self.mapper.ai_service)

    def process_request(self, user_prompt):
        """
        Processa o prompt do usuário e retorna resultado da busca
        
        Args:
            user_prompt: Texto em linguagem natural do usuário
            
        Returns:
            dict: Resultado estruturado da busca
        """
        extraction = self.mapper.extrair_filtros_e_intencao(user_prompt)
        search_data = extraction.get("dados", {})
        
        # Detecta se usuário quer gerar massas de dados
        if self._is_generation_request(user_prompt, search_data):
            return self._generate_data(search_data)
        
        return self._execute_search(search_data)
    
    def _is_generation_request(self, prompt, filters):
        """
        Detecta se o usuário quer gerar massas de dados
        
        Args:
            prompt: Prompt original do usuário
            filters: Filtros extraídos
            
        Returns:
            bool: True se for requisição de geração
        """
        generation_keywords = [
            'crie', 'criar', 'gere', 'gerar', 'massa', 'massas',
            'dados fictícios', 'dados fake', 'exemplos'
        ]
        
        prompt_lower = prompt.lower()
        has_keyword = any(keyword in prompt_lower for keyword in generation_keywords)
        has_count = filters.get('numero_registros_solicitado') is not None
        
        return has_keyword or has_count
    
    def _generate_data(self, filters):
        """
        Gera massas de dados fictícias
        
        Args:
            filters: Filtros com características desejadas
            
        Returns:
            dict: Resposta com dados gerados
        """
        count = filters.get('numero_registros_solicitado', 5)
        
        print(f"\n🤖 Gerando {count} registros fictícios com IA...")
        
        contracts = self.generator.generate_contracts(filters, count)
        
        if contracts:
            return {
                "status": STATUS_SUCCESS,
                "fonte": "gerador_ia",
                "count": len(contracts),
                "data": contracts,
                "message": f"✅ {len(contracts)} registros gerados com sucesso"
            }
        
        return {
            "status": STATUS_NOT_FOUND,
            "message": "Não foi possível gerar os dados"
        }

    def _execute_search(self, filters):
        """
        Executa a busca no repositório e formata a resposta
        
        Args:
            filters: Dicionário com filtros de busca
            
        Returns:
            dict: Resposta formatada com status e dados
        """
        results, source = self.repo.buscar_dados(filters)
        
        if results:
            return {
                "status": STATUS_SUCCESS,
                "fonte": source,
                "count": len(results),
                "data": results
            }
        
        return {
            "status": STATUS_NOT_FOUND, 
            "message": "Não temos dados disponíveis para essa busca"
        }