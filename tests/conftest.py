"""
Configuração do pytest
Adiciona o diretório raiz ao PYTHONPATH
"""
import sys
import os

# Adiciona o diretório raiz ao path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, root_dir)
