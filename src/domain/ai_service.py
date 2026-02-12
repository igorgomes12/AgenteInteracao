"""
Serviço de integração com APIs de IA (Groq, Gemini, etc)
Usa diferentes provedores de IA para processamento de linguagem natural
"""
import json
import os


class AIService:
    """
    Serviço responsável por integração com APIs de IA
    Suporta múltiplos provedores: Groq, Gemini, etc
    """
    
    def __init__(self, api_key=None, provider=None, model_name=None):
        """
        Inicializa o serviço de IA
        
        Args:
            api_key: Chave da API (ou via env GROQ_API_KEY/GEMINI_API_KEY)
            provider: Provedor de IA (groq, gemini) ou via env AI_PROVIDER
            model_name: Nome do modelo ou via env GROQ_MODEL/GEMINI_MODEL
        """
        self.provider = provider or os.getenv('AI_PROVIDER', 'groq')
        self.client = None
        self.model_name = model_name
        
        # Inicializa o provedor apropriado
        if self.provider == 'groq':
            self._init_groq(api_key)
        elif self.provider == 'gemini':
            self._init_gemini(api_key)
        else:
            print("⚠️  Nenhum provedor de IA configurado. Usando extractors regex.")
    
    def _init_groq(self, api_key=None):
        """Inicializa Groq API"""
        api_key = api_key or os.getenv('GROQ_API_KEY')
        self.model_name = self.model_name or os.getenv('GROQ_MODEL', 'llama-3.3-70b-versatile')
        
        if not api_key:
            print("⚠️  GROQ_API_KEY não configurada. Usando extractors regex.")
            return
        
        try:
            from groq import Groq
            self.client = Groq(api_key=api_key)
            print(f"✅ Groq API inicializada com sucesso ({self.model_name})")
        except ImportError:
            print("⚠️  Biblioteca groq não instalada.")
            print("   Execute: pip install groq")
        except Exception as e:
            print(f"⚠️  Erro ao inicializar Groq: {e}")
    
    def _init_gemini(self, api_key=None):
        """Inicializa Gemini API"""
        api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.model_name = self.model_name or os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')
        
        if not api_key:
            print("⚠️  GEMINI_API_KEY não configurada. Usando extractors regex.")
            return
        
        try:
            # Tenta usar a nova biblioteca google-genai primeiro
            try:
                from google import genai
                self.client = genai.Client(api_key=api_key)
                print(f"✅ Gemini API inicializada com sucesso ({self.model_name})")
            except ImportError:
                # Fallback para biblioteca antiga
                import google.generativeai as genai_old
                genai_old.configure(api_key=api_key)
                self.client = genai_old.GenerativeModel(self.model_name)
                print(f"✅ Gemini API inicializada ({self.model_name}) - biblioteca antiga")
        except ImportError:
            print("⚠️  Biblioteca google-genai não instalada.")
            print("   Execute: pip install google-genai")
        except Exception as e:
            print(f"⚠️  Erro ao inicializar Gemini: {e}")
    
    def extract_intent_and_filters(self, prompt):
        """
        Extrai intenção e filtros do prompt usando IA
        
        Args:
            prompt: Texto em linguagem natural do usuário
            
        Returns:
            dict: Estrutura com intenção e filtros extraídos ou None para fallback
        """
        if not self.is_available():
            return None
        
        try:
            system_prompt = self._build_extraction_prompt()
            full_prompt = f"{system_prompt}\n\nPROMPT DO USUÁRIO: {prompt}"
            
            # Chama o provedor apropriado
            if self.provider == 'groq':
                return self._call_groq(full_prompt)
            elif self.provider == 'gemini':
                return self._call_gemini(full_prompt)
            
        except Exception as e:
            print(f"⚠️  Erro ao chamar {self.provider.upper()} API: {e}")
            return None  # Fallback para extractors
    
    def _call_groq(self, prompt):
        """Chama Groq API"""
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        return self._parse_ai_response(response.choices[0].message.content)
    
    def _call_gemini(self, prompt):
        """Chama Gemini API"""
        if hasattr(self.client, 'models'):
            # Nova biblioteca
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            return self._parse_ai_response(response.text)
        else:
            # Biblioteca antiga
            response = self.client.generate_content(prompt)
            return self._parse_ai_response(response.text)
    
    def _build_extraction_prompt(self):
        """Constrói o prompt de sistema para extração de informações"""
        return """Você é um assistente especializado em extrair informações estruturadas de consultas sobre contratos CDC (Crédito Direto ao Consumidor) de veículos.

TAREFA: Analise o prompt do usuário e extraia as seguintes informações em formato JSON:

CAMPOS POSSÍVEIS:
- produto_nome: "CDC" (se mencionar crédito, financiamento, contrato)
- bem_nome: "Veículo" (se mencionar carro, veículo, automóvel)
- tipo_veiculo: "leve" ou "pesado" (carros/motos são leves, caminhões/ônibus são pesados)
- marca: nome da marca do veículo (Chevrolet, Volkswagen, Fiat, Ford, Toyota, etc)
- combustivel: tipo de combustível (Flex, Diesel, Gasolina, Etanol, Híbrido, Elétrico)
- pagamento_atrasado: true (se mencionar atraso, inadimplente, vencido)
- numero_registros_solicitado: número inteiro (se pedir quantidade específica)

FORMATO DE RESPOSTA (JSON válido):
{
  "operacao": "search",
  "dados": {
    "produto_nome": "CDC",
    "bem_nome": "Veículo",
    ...outros campos identificados...
  },
  "contexto": {
    "prompt_original": "texto original",
    "confianca": "alta"
  }
}

REGRAS:
1. Retorne APENAS o JSON, sem texto adicional
2. Inclua apenas os campos que você identificou com certeza
3. Se não identificar nada relevante, retorne apenas: {"operacao": "search", "dados": {}}
4. Normalize valores (ex: "chevrolet" em minúsculo, "Flex" capitalizado)"""
    
    def _parse_ai_response(self, response_text):
        """
        Processa resposta da IA e converte para formato estruturado
        
        Args:
            response_text: Texto da resposta da IA
            
        Returns:
            dict: Estrutura extraída ou None se falhar
        """
        try:
            # Remove markdown code blocks se existirem
            cleaned = response_text.strip()
            if cleaned.startswith('```json'):
                cleaned = cleaned[7:]
            if cleaned.startswith('```'):
                cleaned = cleaned[3:]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            # Parse JSON
            result = json.loads(cleaned)
            
            # Valida estrutura básica
            if 'operacao' not in result:
                result['operacao'] = 'search'
            if 'dados' not in result:
                result['dados'] = {}
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️  Erro ao parsear resposta da IA: {e}")
            print(f"   Resposta recebida: {response_text[:200]}")
            return None
        except Exception as e:
            print(f"⚠️  Erro inesperado ao processar resposta: {e}")
            return None
    
    def is_available(self):
        """
        Verifica se o serviço de IA está disponível
        
        Returns:
            bool: True se IA está configurada e disponível
        """
        return self.client is not None


# Mantém aliases para compatibilidade com código existente
GeminiService = AIService
VertexAIService = AIService
