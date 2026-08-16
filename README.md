# Painel de Inteligência de Ameaças

Aplicação web desenvolvida para o desafio técnico de estágio da Contego.

O sistema consulta endereços IP, domínios e hashes no AlienVault OTX, organiza as evidências em um dashboard, salva o histórico localmente e pode gerar um briefing opcional com Gemini.

## Como executar

### 1. Baixar o projeto

```powershell
git clone https://github.com/Guzooo12/painel-inteligencia-ameacas.git
cd painel-inteligencia-ameacas
```

### 2. Criar e ativar o ambiente virtual

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

### 3. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### 4. Obter as chaves

- crie uma conta no [AlienVault OTX](https://otx.alienvault.com/) e copie a chave na [página da API](https://otx.alienvault.com/api);
- para usar o briefing opcional, crie uma chave no [Google AI Studio](https://aistudio.google.com/app/apikey).

A chave do OTX é obrigatória. A chave do Gemini é opcional.

### 5. Configurar o `.env`

Crie um arquivo chamado `.env` na raiz do projeto, foi criado o .env.example para entendimento de como ficará o .env:

```env
OTX_API_KEY=sua_chave_otx
GEMINI_API_KEY=sua_chave_gemini
```

### 6. Iniciar a aplicação

Execute o comando na raiz do projeto:

```powershell
python -m uvicorn app.main:app --reload
```

Acesse `http://127.0.0.1:8000`.

Se alterar alguma chave no `.env`, pare o servidor com `Ctrl + C` e inicie novamente.

## Funcionalidades

- consulta de IPv4, IPv6, domínio, MD5, SHA-1 e SHA-256;
- validação do indicador antes da consulta externa;
- integração HTTP com AlienVault OTX;
- resultado organizado com até cinco pulses em destaque;
- histórico local com SQLite;
- briefing opcional em linguagem natural com Gemini;
- limite de solicitações para proteger o uso da API de IA;
- tratamento de timeout, autenticação, limite e indisponibilidade;
- interface responsiva;
- 21 testes automatizados.

## Como funciona

```text
Dashboard
    ↓
FastAPI valida o indicador
    ↓
AlienVault OTX retorna os dados
    ↓
Resposta é normalizada
    ↓
Consulta é salva no SQLite
    ↓
Usuário pode gerar um briefing com Gemini
```

A aplicação não entrega diretamente o JSON do OTX. Os campos importantes são selecionados e transformados em um formato próprio para o dashboard.

Zero pulses não significa que o indicador é seguro. Significa somente que o OTX não apresentou evidências naquela consulta.

## Tecnologias

- Python, FastAPI e Uvicorn;
- HTTPX e Pydantic;
- SQLAlchemy e SQLite;
- Jinja2, HTML, CSS e JavaScript;
- Pytest;
- AlienVault OTX e Gemini.

## Estrutura

```text
app/
├── api/           # Rotas da página e da API
├── core/          # Configurações e erros conhecidos
├── integracoes/   # Comunicação HTTP com OTX e Gemini
├── models/        # Tabela do histórico
├── repositories/  # Operações no banco
├── schemas/       # Formatos de entrada e saída
├── services/      # Regras e fluxo da aplicação
├── static/        # CSS, JavaScript e imagens
├── templates/     # Página HTML
├── banco.py       # Configuração do SQLite
└── main.py        # Inicialização do FastAPI

tests/             # Testes automatizados
```

## Endpoints

| Método | Endpoint | Finalidade |
|---|---|---|
| `GET` | `/health` | Verificar se a aplicação responde |
| `POST` | `/api/consultas` | Consultar e salvar um indicador |
| `GET` | `/api/consultas` | Listar o histórico |
| `GET` | `/api/consultas/{id}` | Buscar uma consulta salva |
| `POST` | `/api/consultas/{id}/briefing` | Gerar o briefing opcional |

A documentação automática do FastAPI fica em `http://127.0.0.1:8000/docs`.

## Testes

```powershell
pytest -q
```

Os 21 testes verificam validação, normalização, histórico, tratamento de falhas, geração do briefing, troca automática de modelo e limite de solicitações.

## Decisões principais

### HTTP direto

As integrações usam `httpx` em vez dos SDKs. Isso deixa visíveis a autenticação, o timeout, os códigos HTTP e o tratamento de falhas.

### Resultado baseado em evidências

Os estados são `evidencias_encontradas`, `sem_evidencias` e `indisponivel`. A aplicação não classifica um indicador como seguro apenas pela ausência de pulses.

### Histórico normalizado

O banco salva o formato organizado pela aplicação, não todo o JSON do fornecedor. Entradas inválidas não são salvas. Falhas externas de entradas válidas são registradas como indisponíveis.

### Briefing sob demanda

O briefing não é criado automaticamente nem salvo no banco. O modelo principal é o `gemini-3.6-flash`. Em indisponibilidade ou resposta incompleta, a aplicação tenta o `gemini-3.5-flash-lite`.

O texto é apenas um apoio para leitura. As evidências objetivas continuam visíveis e são a fonte principal da análise.

### Proteção contra chamadas excessivas

O FastAPI permite no máximo cinco briefings por IP a cada minuto e exige um intervalo de 30 segundos para o mesmo IP gerar novamente o briefing da mesma consulta.

Quando o limite é atingido, a API responde com HTTP `429` e uma mensagem amigável informando o tempo aproximado de espera.

