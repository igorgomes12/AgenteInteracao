"""
Gerador de massas de dados usando IA
Responsável por criar registros fictícios de contratos CDC
"""
import json
import random
from datetime import datetime, timedelta


class DataGenerator:
    """
    Gera massas de dados fictícias usando IA ou templates
    """
    
    def __init__(self, ai_service=None):
        """
        Inicializa o gerador de dados
        
        Args:
            ai_service: Instância do AIService (opcional)
        """
        self.ai_service = ai_service
    
    def generate_contracts(self, filters, count=5):
        """
        Gera contratos CDC fictícios baseados nos filtros
        
        Args:
            filters: Dicionário com características desejadas
            count: Número de registros a gerar
            
        Returns:
            list: Lista de contratos gerados
        """
        # Se IA disponível, usa para gerar dados mais realistas
        if self.ai_service and self.ai_service.is_available():
            return self._generate_with_ai(filters, count)
        
        # Fallback: gera com templates
        return self._generate_with_templates(filters, count)
    
    def _generate_with_ai(self, filters, count):
        """Gera dados usando IA"""
        try:
            prompt = self._build_generation_prompt(filters, count)
            
            if self.ai_service.provider == 'groq':
                response = self.ai_service.client.chat.completions.create(
                    model=self.ai_service.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.8,
                    max_tokens=3000
                )
                result_text = response.choices[0].message.content
            elif self.ai_service.provider == 'gemini':
                if hasattr(self.ai_service.client, 'models'):
                    response = self.ai_service.client.models.generate_content(
                        model=self.ai_service.model_name,
                        contents=prompt
                    )
                    result_text = response.text
                else:
                    response = self.ai_service.client.generate_content(prompt)
                    result_text = response.text
            
            # Parse resposta
            contracts = self._parse_generated_data(result_text)
            
            # Se parsing falhar, usa templates
            if not contracts or len(contracts) == 0:
                print("⚠️  IA não retornou dados válidos, usando templates...")
                return self._generate_with_templates(filters, count)
            
            return contracts[:count]
            
        except Exception as e:
            print(f"⚠️  Erro ao gerar com IA: {e}")
            return self._generate_with_templates(filters, count)
    
    def _build_generation_prompt(self, filters, count):
        """Constrói prompt para geração de dados"""
        combustivel = filters.get('combustivel', 'Gasolina')
        tipo_veiculo = filters.get('tipo_veiculo', 'Leve')
        marca = filters.get('marca', '')
        pagamento_atrasado = filters.get('pagamento_atrasado', False)
        
        prompt = f"""Gere {count} registros FICTÍCIOS de contratos CDC (Crédito Direto ao Consumidor) para veículos.

REQUISITOS:
- Combustível: {combustivel}
- Tipo de veículo: {tipo_veiculo}
"""
        
        if marca:
            prompt += f"- Marca: {marca}\n"
        
        if pagamento_atrasado:
            prompt += "- Pagamento atrasado: SIM (mais de 90 dias)\n"
        else:
            prompt += "- Pagamento atrasado: NÃO\n"
        
        prompt += """
FORMATO JSON (retorne APENAS o array JSON, sem texto adicional):
[
  {
    "id_contrato": "CDC###",
    "produto": "CDC",
    "cliente": "Nome Completo",
    "valor_financiado": 45000.00,
    "taxa_juros_mensal": 1.89,
    "taxa_juros_anual": 25.12,
    "prazo_pagamento": 48,
    "valor_parcela": 1289.50,
    "data_inicial": "2023-01-15",
    "data_final": "2027-01-15",
    "veiculo": {
      "marca": "Chevrolet",
      "modelo": "Onix Plus",
      "placa": "ABC1D23",
      "ano_fabricacao": 2022,
      "ano_modelo": 2023,
      "combustivel": "Gasolina",
      "tipo": "Leve",
      "cor": "Branco",
      "valor_avaliado": 52000.00
    },
    "pagamento_atrasado": true,
    "dias_atraso": 95
  }
]

REGRAS:
1. Use nomes brasileiros realistas
2. Valores financiados entre 30.000 e 80.000
3. Taxa de juros mensal entre 1.5% e 2.5%
4. Prazo entre 24 e 60 meses
5. Placas no formato Mercosul (ABC1D23)
6. Anos de fabricação entre 2020 e 2024
7. Se pagamento atrasado, dias_atraso entre 91 e 180
8. IDs sequenciais (CDC101, CDC102, etc)
9. Retorne APENAS o JSON, sem markdown ou explicações
"""
        
        return prompt
    
    def _parse_generated_data(self, text):
        """Parse da resposta da IA"""
        try:
            # Remove markdown se existir
            cleaned = text.strip()
            if '```json' in cleaned:
                cleaned = cleaned.split('```json')[1].split('```')[0]
            elif '```' in cleaned:
                cleaned = cleaned.split('```')[1].split('```')[0]
            
            cleaned = cleaned.strip()
            
            # Parse JSON
            data = json.loads(cleaned)
            
            # Se retornou objeto com chave, extrai array
            if isinstance(data, dict) and 'contratos' in data:
                return data['contratos']
            
            # Se já é array, retorna
            if isinstance(data, list):
                return data
            
            return []
            
        except Exception as e:
            print(f"⚠️  Erro ao parsear dados gerados: {e}")
            return []
    
    def _generate_with_templates(self, filters, count):
        """Gera dados usando templates fixos"""
        contracts = []
        
        combustivel = filters.get('combustivel', 'Gasolina')
        tipo_veiculo = filters.get('tipo_veiculo', 'Leve')
        marca = filters.get('marca', self._random_brand())
        pagamento_atrasado = filters.get('pagamento_atrasado', False)
        
        nomes = [
            "João Silva", "Maria Santos", "Pedro Oliveira", "Ana Costa",
            "Carlos Souza", "Juliana Lima", "Roberto Alves", "Fernanda Rocha",
            "Lucas Martins", "Camila Ferreira", "Bruno Cardoso", "Patricia Dias"
        ]
        
        modelos = self._get_models_by_brand(marca)
        cores = ["Branco", "Prata", "Preto", "Vermelho", "Azul", "Cinza"]
        
        for i in range(count):
            contract_id = f"CDC{100 + i + random.randint(1, 900)}"
            
            valor_financiado = round(random.uniform(30000, 80000), 2)
            taxa_mensal = round(random.uniform(1.5, 2.5), 2)
            taxa_anual = round(taxa_mensal * 12, 2)
            prazo = random.choice([24, 36, 48, 60])
            valor_parcela = round(valor_financiado / prazo * (1 + taxa_mensal/100), 2)
            
            data_inicial = datetime.now() - timedelta(days=random.randint(180, 730))
            data_final = data_inicial + timedelta(days=prazo * 30)
            
            dias_atraso = 0
            if pagamento_atrasado:
                dias_atraso = random.randint(91, 180)
            
            ano_fab = random.randint(2020, 2024)
            
            contract = {
                "id_contrato": contract_id,
                "produto": "CDC",
                "cliente": random.choice(nomes),
                "valor_financiado": valor_financiado,
                "taxa_juros_mensal": taxa_mensal,
                "taxa_juros_anual": taxa_anual,
                "prazo_pagamento": prazo,
                "valor_parcela": valor_parcela,
                "data_inicial": data_inicial.strftime("%Y-%m-%d"),
                "data_final": data_final.strftime("%Y-%m-%d"),
                "veiculo": {
                    "marca": marca,
                    "modelo": random.choice(modelos),
                    "placa": self._generate_plate(),
                    "ano_fabricacao": ano_fab,
                    "ano_modelo": ano_fab + 1,
                    "combustivel": combustivel,
                    "tipo": tipo_veiculo,
                    "cor": random.choice(cores),
                    "valor_avaliado": round(valor_financiado * random.uniform(1.1, 1.3), 2)
                },
                "pagamento_atrasado": pagamento_atrasado,
                "dias_atraso": dias_atraso
            }
            
            contracts.append(contract)
        
        return contracts
    
    @staticmethod
    def _random_brand():
        """Retorna marca aleatória"""
        brands = ["Chevrolet", "Volkswagen", "Fiat", "Ford", "Toyota", "Honda", "Hyundai"]
        return random.choice(brands)
    
    @staticmethod
    def _get_models_by_brand(brand):
        """Retorna modelos por marca"""
        models = {
            "Chevrolet": ["Onix", "Onix Plus", "Tracker", "S10", "Spin"],
            "Volkswagen": ["Gol", "Polo", "T-Cross", "Nivus", "Saveiro"],
            "Fiat": ["Argo", "Mobi", "Toro", "Strada", "Pulse"],
            "Ford": ["Ka", "EcoSport", "Ranger", "Territory"],
            "Toyota": ["Corolla", "Hilux", "SW4", "Yaris"],
            "Honda": ["Civic", "City", "HR-V", "WR-V"],
            "Hyundai": ["HB20", "Creta", "Tucson", "ix35"]
        }
        return models.get(brand, ["Modelo Genérico"])
    
    @staticmethod
    def _generate_plate():
        """Gera placa no formato Mercosul"""
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        digits = "0123456789"
        
        plate = ""
        plate += random.choice(letters)
        plate += random.choice(letters)
        plate += random.choice(letters)
        plate += random.choice(digits)
        plate += random.choice(letters)
        plate += random.choice(digits)
        plate += random.choice(digits)
        
        return plate
