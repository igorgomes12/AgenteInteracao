"""
Interface interativa para o usuário conversar com o agente em linguagem natural
"""
from src.application.agent_core import InteractionAgent
from src.config.constants import (
    UI_SEPARATOR, UI_LINE, EXIT_COMMANDS, HELP_COMMANDS,
    DEFAULT_PROJECT_ID, DEFAULT_LOCATION, DATABASE_FILE, DATA_DIR
)
import json
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()


class ChatUI:
    """Gerencia a interface do chat interativo"""
    
    @staticmethod
    def display_result(result):
        """Exibe o resultado em formato JSON"""
        print(f"\n{UI_LINE}")
        
        status = result.get('status')
        
        # Exibe mensagem se houver
        if 'message' in result:
            print(result['message'])
        
        if status == 'success' and 'data' in result:
            data = result.get('data', [])
            fonte = result.get('fonte', '')
            
            # Se for dados gerados, mostra todos os registros
            if fonte == 'gerador_ia' and isinstance(data, list):
                print(f"\n📊 Total de registros: {len(data)}\n")
                for idx, item in enumerate(data, 1):
                    print(f"--- Registro {idx} ---")
                    print(json.dumps(item, indent=2, ensure_ascii=False))
                    if idx < len(data):
                        print()
            # Se for estatísticas, mostra o primeiro item
            elif data and isinstance(data, list) and len(data) > 0:
                print(json.dumps(data[0], indent=2, ensure_ascii=False))
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        
        print(UI_LINE)
    
    @staticmethod
    def display_help():
        """Exibe exemplos de prompts"""
        print("\n💡 Exemplos de consultas:")
        print("\n  📊 BUSCAR DADOS EXISTENTES:")
        print("  • 'Buscar CDC de carros flex'")
        print("  • 'Mostrar financiamentos de veículos com atraso'")
        print("  • 'Contratos de veículos a gasolina'")
        
        print("\n  🤖 GERAR MASSAS DE DADOS (com IA):")
        print("  • 'Crie 5 massas de dados CDC com financiamento em atraso mais de 90 dias, combustível gasolina'")
        print("  • 'Gerar 3 contratos de veículos flex sem atraso'")
        print("  • 'Criar 10 registros de CDC de carros diesel'")
        
        print("\n⌨️  COMANDOS:")
        print("  • 'ajuda' ou 'help' - Mostra esta ajuda")
        print("  • 'sair' ou 'exit' - Encerra")
        print()
    
    @staticmethod
    def display_welcome():
        """Exibe mensagem de boas-vindas"""
        print(UI_SEPARATOR)
        print("🔍 CONSULTA DE DADOS CDC")
        print(UI_SEPARATOR)
        print("\nDigite sua consulta!")
        print("Digite 'ajuda' para ver exemplos ou 'sair' para encerrar.")
        print(UI_SEPARATOR)
    
    @staticmethod
    def display_goodbye():
        """Exibe mensagem de despedida"""
        print("\n👋 Até logo!\n")

def main():
    """Função principal do chat interativo"""
    db_path = os.path.join(DATA_DIR, DATABASE_FILE)
    
    # Obtém API key do ambiente (se configurada)
    api_key = os.getenv('GEMINI_API_KEY')
    
    agent = InteractionAgent(
        project_id=DEFAULT_PROJECT_ID,
        location=DEFAULT_LOCATION,
        db_path=db_path,
        api_key=api_key
    )
    
    ui = ChatUI()
    ui.display_welcome()
    
    while True:
        try:
            prompt = input("\n💬 Você: ").strip()
            
            if not prompt:
                continue
            
            if prompt.lower() in EXIT_COMMANDS:
                ui.display_goodbye()
                break
            
            if prompt.lower() in HELP_COMMANDS:
                ui.display_help()
                continue
            
            result = agent.process_request(prompt)
            ui.display_result(result)
            
        except KeyboardInterrupt:
            ui.display_goodbye()
            break
        except Exception as e:
            print(f"\n⚠️  Erro: {e}\n")

if __name__ == "__main__":
    main()
