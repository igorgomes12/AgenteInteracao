"""
API simples para consulta de dados CDC
Retorna JSON com estatísticas agregadas
"""
from src.application.agent_core import InteractionAgent
from src.config.constants import (
    DEFAULT_PROJECT_ID, DEFAULT_LOCATION, 
    DATABASE_FILE, DATA_DIR, STATUS_SUCCESS
)
import json
import sys
import os


class ConsultaAPI:
    """API para consultas programáticas ao sistema CDC"""
    
    def __init__(self, project_id=None, location=None, db_path=None):
        self.agent = InteractionAgent(
            project_id=project_id or DEFAULT_PROJECT_ID,
            location=location or DEFAULT_LOCATION,
            db_path=db_path or os.path.join(DATA_DIR, DATABASE_FILE)
        )
    
    def consultar(self, prompt):
        """
        Processa uma consulta e retorna JSON
        
        Args:
            prompt: Texto da consulta em linguagem natural
            
        Returns:
            dict ou list: Resultado da consulta em formato JSON
        """
        result = self.agent.process_request(prompt)
        return self._format_response(result)
    
    def _format_response(self, result):
        """Formata a resposta para retorno da API"""
        if result.get('status') == STATUS_SUCCESS and 'data' in result:
            data = result.get('data', [])
            if data and isinstance(data, list):
                return data[0] if len(data) == 1 else data
        
        return result

def main():
    """Função principal para uso via linha de comando"""
    api = ConsultaAPI()
    
    if len(sys.argv) > 1:
        # Consulta via argumento
        prompt = ' '.join(sys.argv[1:])
        resultado = api.consultar(prompt)
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    else:
        # Modo interativo simplificado
        print("API de Consulta CDC - Digite sua consulta ou 'sair' para encerrar\n")
        
        while True:
            try:
                prompt = input("Consulta: ").strip()
                
                if not prompt or prompt.lower() in ['sair', 'exit', 'quit']:
                    break
                
                resultado = api.consultar(prompt)
                print("\nResultado:")
                print(json.dumps(resultado, indent=2, ensure_ascii=False))
                print()
                
            except KeyboardInterrupt:
                print("\n\nEncerrando...")
                break
            except Exception as e:
                print(f"Erro: {e}\n")

if __name__ == "__main__":
    main()



# 🚀 Quando tiver acesso ao Vertex AI
# Você só precisa:

# Descomentar os imports
# Implementar os métodos marcados com TODO
# O resto do código já funciona!