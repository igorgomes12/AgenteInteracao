"""
Ponto de entrada principal do sistema
"""
from src.config.constants import UI_SEPARATOR


def display_menu():
    """Exibe o menu principal"""
    print(UI_SEPARATOR)
    print("🔍 SISTEMA DE CONSULTA CDC")
    print(UI_SEPARATOR)
    print("\nEscolha uma opção:")
    print("  1. Chat Interativo")
    print("  2. API de Consulta")
    print("  3. Sair")
    print(UI_SEPARATOR)


def main():
    """Função principal do sistema"""
    display_menu()
    
    option = input("\nOpção: ").strip()
    
    if option == "1":
        from src.presentation.chat_interativo import main as chat_main
        chat_main()
    elif option == "2":
        from src.presentation.api_consulta import main as api_main
        api_main()
    elif option == "3":
        print("\n👋 Até logo!\n")
    else:
        print("\n⚠️  Opção inválida!\n")

if __name__ == "__main__":
    main()
