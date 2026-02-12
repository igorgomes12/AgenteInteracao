"""
Testes unitários para RepositoryLayer
"""
import pytest
import json
import os
from src.infrastructure.repository_layer import RepositoryLayer


class TestRepositoryLayer:
    """Testes para a camada de repositório"""
    
    @pytest.fixture
    def repo(self, tmp_path):
        """Fixture que cria uma instância do RepositoryLayer com DB temporário"""
        db_path = tmp_path / "test_database.json"
        return RepositoryLayer(str(db_path))
    
    @pytest.fixture
    def repo_com_dados_cdc(self, tmp_path):
        """Fixture com dados CDC de teste"""
        db_path = tmp_path / "test_database.json"
        cdc_path = tmp_path / "dados_carros_cdc.json"
        
        # Cria dados de teste
        dados_cdc = {
            "contratos_cdc": [
                {
                    "id_contrato": "CDC001",
                    "produto": "CDC",
                    "cliente": "João Silva",
                    "valor_financiado": 45000.0,
                    "veiculo": {
                        "marca": "Chevrolet",
                        "modelo": "Onix",
                        "tipo": "Leve",
                        "combustivel": "Flex"
                    },
                    "pagamento_atrasado": True,
                    "dias_atraso": 12
                },
                {
                    "id_contrato": "CDC002",
                    "produto": "CDC",
                    "cliente": "Maria Santos",
                    "valor_financiado": 85000.0,
                    "veiculo": {
                        "marca": "Mercedes-Benz",
                        "modelo": "Sprinter",
                        "tipo": "Pesado",
                        "combustivel": "Diesel"
                    },
                    "pagamento_atrasado": False,
                    "dias_atraso": 0
                },
                {
                    "id_contrato": "CDC003",
                    "produto": "CDC",
                    "cliente": "Pedro Costa",
                    "valor_financiado": 52000.0,
                    "veiculo": {
                        "marca": "Chevrolet",
                        "modelo": "Tracker",
                        "tipo": "Leve",
                        "combustivel": "Flex"
                    },
                    "pagamento_atrasado": True,
                    "dias_atraso": 25
                }
            ]
        }
        
        with open(cdc_path, 'w', encoding='utf-8') as f:
            json.dump(dados_cdc, f, ensure_ascii=False, indent=2)
        
        repo = RepositoryLayer(str(db_path))
        repo.local_db_path = str(db_path)
        
        # Ajusta o caminho para encontrar o arquivo CDC
        original_buscar = repo._buscar_contratos_cdc
        def buscar_com_path_correto(filtros):
            repo_dir = os.path.dirname(repo.local_db_path)
            caminho_contratos = str(cdc_path)
            
            if not os.path.exists(caminho_contratos):
                return []
            
            with open(caminho_contratos, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            
            contratos = dados.get('contratos_cdc', [])
            contratos_filtrados = repo._aplicar_filtros_contratos(contratos, filtros)
            
            if not contratos_filtrados:
                return []
            
            estatisticas = repo._gerar_estatisticas(contratos_filtrados, filtros)
            return [estatisticas]
        
        repo._buscar_contratos_cdc = buscar_com_path_correto
        return repo
    
    def test_inicializacao_cria_db(self, tmp_path):
        """Testa que a inicialização cria o arquivo de banco"""
        db_path = tmp_path / "new_db.json"
        repo = RepositoryLayer(str(db_path))
        
        assert os.path.exists(db_path)
    
    def test_db_inicial_tem_estrutura_correta(self, repo):
        """Testa que o DB inicial tem a estrutura correta"""
        dados = repo._ler_db()
        
        assert "produto" in dados
        assert isinstance(dados["produto"], list)
    
    def test_filtro_tipo_veiculo_leve(self, repo_com_dados_cdc):
        """Testa filtro por tipo de veículo leve"""
        filtros = {"tipo_veiculo": "leve"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["tipo_veiculo"] == "Leve"
    
    def test_filtro_tipo_veiculo_pesado(self, repo_com_dados_cdc):
        """Testa filtro por tipo de veículo pesado"""
        filtros = {"tipo_veiculo": "pesado"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["tipo_veiculo"] == "Pesado"
    
    def test_filtro_combustivel_flex(self, repo_com_dados_cdc):
        """Testa filtro por combustível flex"""
        filtros = {"combustivel": "flex"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["combustivel"] == "Flex"
    
    def test_filtro_combustivel_diesel(self, repo_com_dados_cdc):
        """Testa filtro por combustível diesel"""
        filtros = {"combustivel": "diesel"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["combustivel"] == "Diesel"
    
    def test_filtro_pagamento_atrasado(self, repo_com_dados_cdc):
        """Testa filtro por pagamento atrasado"""
        filtros = {"pagamento_atrasado": True}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["pagamento_atrasado"] == "sim"
    
    def test_filtro_marca_chevrolet(self, repo_com_dados_cdc):
        """Testa filtro por marca Chevrolet"""
        filtros = {"marca": "chevrolet"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["marca"] == "Chevrolet"
    
    def test_filtros_multiplos(self, repo_com_dados_cdc):
        """Testa múltiplos filtros combinados"""
        filtros = {
            "tipo_veiculo": "leve",
            "combustivel": "flex",
            "pagamento_atrasado": True,
            "marca": "chevrolet"
        }
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert len(resultado) > 0
        assert resultado[0]["tipo_veiculo"] == "Leve"
        assert resultado[0]["combustivel"] == "Flex"
        assert resultado[0]["pagamento_atrasado"] == "sim"
        assert resultado[0]["marca"] == "Chevrolet"
    
    def test_estatisticas_contem_numero_registros(self, repo_com_dados_cdc):
        """Testa que estatísticas contêm número de registros"""
        filtros = {"tipo_veiculo": "leve"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert "numero_registros" in resultado[0]
        assert resultado[0]["numero_registros"] > 0
    
    def test_estatisticas_atraso_calculadas(self, repo_com_dados_cdc):
        """Testa que estatísticas de atraso são calculadas"""
        filtros = {"pagamento_atrasado": True}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert "dias_em_atraso_min" in resultado[0]
        assert "dias_em_atraso_max" in resultado[0]
        assert "dias_em_atraso_medio" in resultado[0]
    
    def test_inserir_produto_sucesso(self, repo):
        """Testa inserção de produto com sucesso"""
        payload = {
            "produto": [{
                "produto_nome": "Leasing",
                "sinonimos": ["leasing", "arrendamento"]
            }]
        }
        
        resultado, sucesso = repo.inserir_produto(payload)
        
        assert sucesso is True
        assert resultado["status"] == "success"
    
    def test_inserir_produto_duplicado(self, repo):
        """Testa que não permite inserir produto duplicado"""
        payload = {
            "produto": [{
                "produto_nome": "CDC",
                "sinonimos": ["cdc"]
            }]
        }
        
        repo.inserir_produto(payload)
        resultado, sucesso = repo.inserir_produto(payload)
        
        assert sucesso is False
        assert "já existe" in resultado["message"]
    
    def test_atualizar_produto_sucesso(self, repo):
        """Testa atualização de produto com sucesso"""
        # Primeiro insere
        payload_insert = {
            "produto": [{
                "produto_nome": "CDC",
                "sinonimos": ["cdc"]
            }]
        }
        repo.inserir_produto(payload_insert)
        
        # Depois atualiza
        payload_update = {
            "produto": [{
                "produto_nome": "CDC",
                "sinonimos": ["cdc", "credito direto"]
            }]
        }
        
        resultado, sucesso = repo.atualizar_produto(payload_update)
        
        assert sucesso is True
        assert resultado["status"] == "success"
    
    def test_deletar_produto_sucesso(self, repo):
        """Testa deleção de produto com sucesso"""
        # Primeiro insere
        payload_insert = {
            "produto": [{
                "produto_nome": "CDC",
                "sinonimos": ["cdc"]
            }]
        }
        repo.inserir_produto(payload_insert)
        
        # Depois deleta
        payload_delete = {
            "produto": [{
                "produto_nome": "CDC"
            }]
        }
        
        resultado, sucesso = repo.deletar_produto(payload_delete)
        
        assert sucesso is True
        assert resultado["status"] == "success"
    
    def test_fonte_contratos_cdc(self, repo_com_dados_cdc):
        """Testa que a fonte retornada é CONTRATOS_CDC"""
        filtros = {"tipo_veiculo": "leve"}
        resultado, fonte = repo_com_dados_cdc.buscar_dados(filtros)
        
        assert fonte == "CONTRATOS_CDC"
