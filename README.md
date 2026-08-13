# Painel de Inteligência de Ameaças

Projeto criado para o desafio técnico de estágio em Desenvolvimento de Software da Contego.

> Este README ainda está em construção. Vou atualizar e reescrever algumas partes conforme o projeto avançar.

## Sobre o projeto

A ideia é criar uma aplicação web para consultar indicadores de ameaça usando o AlienVault OTX.

O usuário poderá pesquisar:

- endereço IP;
- domínio;
- hash de arquivo.

O sistema vai consultar o OTX, organizar a resposta para facilitar a leitura e salvar um histórico local das consultas.

## Minha linha de raciocínio

Antes de criar as rotas e o dashboard, comecei estudando a API do OTX. Fiz isso para entender como consultar os três tipos de indicador e quais informações a API realmente retorna.

O desenvolvimento foi separado nesta ordem:

```text
Entender e testar o OTX
    ↓
Definir como os dados serão organizados
    ↓
Preparar a base do FastAPI
    ↓
Implementar a consulta e os erros
    ↓
Salvar o histórico
    ↓
Construir o dashboard
    ↓
Testar e revisar
```

## Sprints do projeto

### Sprint 1 — Entender e validar o OTX (Feito)

Entender como consultar IP, domínio e hash antes de começar a aplicação.

Nesta sprint testei a autenticação, os três tipos de indicador e alguns campos retornados pelo OTX. Também percebi que a quantidade de pulses não deve ser usada sozinha para definir o risco.

### Sprint 2 — Definir como os dados serão tratados (Feito)

Decidir como receber, organizar, apresentar e salvar os resultados.

Nesta sprint defini que o usuário vai selecionar o tipo, o back-end vai validar a entrada e um único endpoint vai coordenar a consulta. A resposta terá um formato próprio para o dashboard não depender diretamente do JSON do OTX.

### Sprint 3 — Preparar a base do FastAPI (Feito)

Criar a estrutura inicial com configuração segura e uma rota para verificar a aplicação.

Nesta sprint configurei a leitura da chave pelo `.env`, protegi o segredo com `.gitignore` e `SecretStr`, criei a aplicação FastAPI e testei a rota `/health`.

### Sprint 4 — Implementar a consulta (Começando...)

Validar os indicadores, consultar o OTX e tratar possíveis erros.

### Sprint 5 — Implementar o histórico

Salvar localmente as consultas válidas e permitir que sejam visualizadas depois.

### Sprint 6 — Construir o dashboard

Criar uma interface simples para realizar consultas, mostrar resultados e acessar o histórico.

### Sprint 7 — Testar e revisar

Testar os principais cenários e revisar segurança, mensagens de erro e organização.

### Sprint 8 — Preparar a entrega

Finalizar a documentação, adicionar imagens e preparar a apresentação do projeto.

## Decisões tomadas

### AlienVault OTX

Escolhi o OTX porque ele permite consultar IP, domínio e hash. Testei os três tipos antes de confirmar a escolha.

### Requisições HTTP diretas

Vou usar `httpx` para fazer as requisições, em vez do SDK do OTX. Já tenho mais contato com HTTP e dessa forma consigo entender e controlar melhor a autenticação, o timeout e os códigos de erro.

### Um endpoint de consulta

O usuário vai selecionar o tipo do indicador e informar o valor. O back-end também vai validar a entrada antes de consultar o OTX.

A aplicação terá um endpoint principal de consulta, pois IP, domínio e hash fazem parte do mesmo caso de uso.

### Resposta padronizada

O OTX retorna dados diferentes para cada tipo. Por isso, a aplicação vai transformar as respostas em um formato próprio, com informações comuns e alguns detalhes específicos.

Assim, o dashboard não precisa entender diretamente o JSON do OTX.

### Resultado baseado em evidências

O sistema não vai classificar um indicador simplesmente como seguro ou malicioso. Os estados iniciais serão:

- evidências encontradas;
- nenhuma evidência encontrada;
- resultado indisponível.

Serão mostrados até cinco pulses para manter a resposta clara.

### Histórico

O histórico vai salvar o resultado já organizado pela aplicação. Consultas válidas também serão registradas quando ocorrer uma falha no serviço externo. Entradas inválidas não serão salvas.

### Estrutura do projeto

O projeto será uma aplicação única, organizada em módulos. Para o front-end serão usados HTML, CSS e JavaScript simples.

## O que aprendi até agora

### IOC

IOC significa indicador de comprometimento. Pode ser um IP, domínio ou hash relacionado a uma possível ameaça. O indicador sozinho não confirma um ataque; ele precisa de contexto.

### Pulse

Um pulse é um conjunto de informações publicado no OTX. Ele pode relacionar indicadores com campanhas, malware, tags e referências.

A quantidade de pulses não representa automaticamente a gravidade de uma ameaça, porque eles podem ter autores, datas e níveis de qualidade diferentes.

### Ausência de evidências

Quando o OTX retorna zero pulses, isso não quer dizer que o indicador é seguro. Significa apenas que não foram encontradas evidências naquela consulta e naquela fonte.

### ASN

O ASN identifica a rede ou organização que anuncia um endereço IP na internet. Ele ajuda a entender a origem da infraestrutura, mas não quer dizer que toda a rede seja maliciosa.

A localização de um IP também é aproximada. Por isso, país e ASN são mais úteis para este projeto do que uma localização apresentada como exata.

## Testes realizados no OTX

Foram feitas consultas manuais antes da implementação:

| Tipo | Indicador usado | Resultado |
|---|---|---|
| Domínio | `google.com` | Nenhum pulse encontrado |
| Domínio | `aoldaily.com` | Evidências encontradas |
| IPv4 | `69.73.130.198` | Evidências e dados da rede encontrados |
| Hash MD5 | Hash público do arquivo de teste EICAR | Evidências encontradas |

Nenhum domínio, IP ou arquivo suspeito foi acessado ou executado. Os valores foram apenas consultados na base do OTX.

## O que está pronto

Até agora, a aplicação possui:

- configuração da chave por variável de ambiente;
- proteção do `.env` pelo `.gitignore`;
- base do FastAPI;
- rota `GET /health`;
- dependências do projeto;
- validação inicial da estrutura e da rota de saúde.

A rota `/health` confirma que a aplicação iniciou e consegue responder:

```json
{"status": "ok"}
```

Ela ainda não testa a conexão com o OTX nem com o banco de dados.

## Como executar

### 1. Obter uma chave do AlienVault OTX

1. Acesse o [AlienVault OTX](https://otx.alienvault.com/).
2. Crie uma conta gratuita ou entre em uma conta existente.
3. Confirme seu cadastro, se for solicitado.
4. Com a conta conectada, acesse a [página da API](https://otx.alienvault.com/api).
5. Localize e copie sua chave OTX.

Não publique essa chave, não coloque seu valor diretamente no código e não envie o arquivo `.env` para o GitHub.

### 2. Preparar o ambiente

Crie e ative o ambiente virtual no Windows:

```text
python -m venv .venv
.venv\Scripts\activate
```

Instale as dependências:

```text
pip install -r requirements.txt
```

### 3. Configurar a chave

Crie uma cópia do arquivo `.env.example` com o nome `.env` e adicione a chave:

```text
OTX_API_KEY=sua_chave
```

O `.env` já está protegido pelo `.gitignore`.

### 4. Iniciar a aplicação

Inicie a aplicação:

```text
uvicorn app.main:app --reload
```

Abra `http://127.0.0.1:8000/health`. A resposta esperada é:

```json
{"status": "ok"}
```

## Próxima etapa

A próxima etapa será definir os modelos de entrada e saída, validar os indicadores e implementar o cliente HTTP responsável pela comunicação com o OTX.
