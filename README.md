# Sistema de Consulta CDC

Sistema de consulta de dados de contratos CDC (Crédito Direto ao Consumidor) com processamento de linguagem natural.

## Estrutura do Projeto (SOLID)

```
agente_de_intencao/
├── src/
│   ├── presentation/          # Camada de Apresentação
│   │   ├── api_consulta.py    # API de consulta
│   │   └── chat_interativo.py # Interface interativa
│   │
│   ├── application/           # Camada de Aplicação
│   │   └── agent_core.py      # Orquestração e lógica de negócio
│   │
│   ├── domain/                # Camada de Domínio
│   │   └── mapping_layer.py   # Mapeamento de termos e extração
│   │
│   └── infrastructure/        # Camada de Infraestrutura
│       └── repository_layer.py # Acesso a dados
│
└── data/                      # Dados
    ├── database.json          # Banco de dados local
    ├── dados_carros_cdc.json  # Contratos CDC
    └── mapeamento_termos.json # Mapeamento de termos
```

## Camadas SOLID

### 1. Presentation (Apresentação)
- **Responsabilidade**: Interface com o usuário
- **Arquivos**: `api_consulta.py`, `chat_interativo.py`
- **Função**: Recebe entrada do usuário e exibe resultados

### 2. Application (Aplicação)
- **Responsabilidade**: Orquestração e casos de uso
- **Arquivos**: `agent_core.py`
- **Função**: Coordena o fluxo entre camadas

### 3. Domain (Domínio)
- **Responsabilidade**: Regras de negócio
- **Arquivos**: `mapping_layer.py`
- **Função**: Extração de intenções e mapeamento de termos

### 4. Infrastructure (Infraestrutura)
- **Responsabilidade**: Acesso a dados externos
- **Arquivos**: `repository_layer.py`
- **Função**: Persistência e consulta de dados

## Como Usar

### Chat Interativo
```bash
python -m src.presentation.chat_interativo
```

### API de Consulta
```bash
python -m src.presentation.api_consulta "Buscar CDC de veículos leves flex em atraso"
```

## Princípios SOLID Aplicados

- **S** - Single Responsibility: Cada camada tem uma responsabilidade única
- **O** - Open/Closed: Extensível sem modificar código existente
- **L** - Liskov Substitution: Camadas podem ser substituídas
- **I** - Interface Segregation: Interfaces específicas por camada
- **D** - Dependency Inversion: Dependências apontam para abstrações
