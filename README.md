# Entrelinhas — Biblioteca & Cultura

O **Entrelinhas** é um aplicativo de biblioteca digital desenvolvido com **React Native + Expo** e uma API em **Python + FastAPI**. O aplicativo apresenta livros, capas, sinopses e perfis biográficos dos autores. A área administrativa permite cadastrar, editar e excluir livros e autores, protegida por senha.

## 1. Arquitetura

O aplicativo **não acessa o banco diretamente**. Todas as operações continuam passando pela API FastAPI:

```text
Aplicativo React Native / Expo Go / Expo Web
                  │ requisições HTTP
                  ▼
             API FastAPI
          GET · POST · PUT · DELETE
                  │ SQLAlchemy + psycopg
                  ▼
        Supabase PostgreSQL (nuvem)
```

O SQLite deixou de ser o banco usado pela API em execução. O arquivo `api_biblioteca/biblioteca.db` foi mantido somente como **origem opcional para importar os dados antigos** com o script de migração. A API exige a configuração `SUPABASE_DATABASE_URL` e não volta silenciosamente a usar SQLite.

## 2. Catálogo inicial

O catálogo de demonstração contém quatro autores e dois livros por autor (oito livros no total):

- **Clarice Lispector:** *A Hora da Estrela* e *Perto do Coração Selvagem*.
- **George Orwell:** *1984* e *A Revolução dos Bichos*.
- **Fiódor Dostoiévski:** *Crime e Castigo* e *Os Irmãos Karamázov*.
- **C. S. Lewis:** *O Leão, a Feiticeira e o Guarda-Roupa* e *Cartas de um Diabo a seu Aprendiz*.

As capas são carregadas por URLs externas. A disponibilidade das imagens depende do serviço de origem e da conexão com a internet.

## 3. Estrutura do projeto

```text
Entrelinhas/
├── api_biblioteca/
│   ├── main.py                        # Endpoints FastAPI
│   ├── database.py                    # Conexão com Supabase PostgreSQL
│   ├── models.py                      # Tabelas autores e livros
│   ├── schemas.py                     # Validação dos dados
│   ├── catalogo.py                    # Biografias iniciais
│   ├── .env.example                   # Modelo de configuração (sem segredos)
│   ├── migrar_sqlite_para_supabase.py # Importação opcional do banco SQLite antigo
│   ├── biblioteca.db                  # Origem da migração; não é usado pela API
│   ├── requirements.txt
│   └── tests/
└── aplicativo_biblioteca/
    ├── App.js
    ├── index.js
    ├── app.json
    ├── package.json
    └── .env.example
```

## 4. Como executar o projeto

O aplicativo depende de dois serviços em funcionamento:

1. **API FastAPI:** responsável por disponibilizar os dados e realizar as operações no banco Supabase.
2. **Aplicativo Expo:** responsável por apresentar a interface e consumir os dados disponibilizados pela API.

A API deve permanecer em execução enquanto o aplicativo estiver sendo utilizado.

### 4.1. Executar pelo computador usando GitHub Codespaces

**Etapa 1 — Abrir o projeto**

1. Acesse o repositório Entrelinhas no GitHub.
2. Abra o projeto no GitHub Codespaces.
3. Aguarde o ambiente carregar.
4. Abra o terminal integrado.

**Etapa 2 — Iniciar a API**

No primeiro terminal, execute:

```bash
cd /workspaces/Entrelinhas/api_biblioteca
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Acesse a aba **Ports**, localize a porta 8000 e copie o endereço público. Para consultar os endpoints, acrescente `/docs` ao endereço.

**Etapa 3 — Iniciar o aplicativo**

Abra um segundo terminal, sem fechar o primeiro:

```bash
cd /workspaces/Entrelinhas/aplicativo_biblioteca
npm install
```

Configure o endereço público da API, substituindo pelo endereço atual da porta 8000:

```bash
export EXPO_PUBLIC_API_URL="https://SEU-ENDERECO-DA-API"
```

Inicie o Expo:

```bash
npx expo start
```

**Etapa 4 — Visualizar no computador**

Com o Expo em execução, pressione `w` no terminal, se a opção Web estiver disponível. Caso necessário, instale as dependências Web:

```bash
npx expo install react-dom react-native-web
```

Depois reinicie o Expo e pressione `w` para abrir o aplicativo no navegador.

### 4.2. Executar utilizando somente o celular (sem computador físico)

É possível utilizar o GitHub Codespaces pelo navegador do próprio celular. O ambiente de desenvolvimento funciona na nuvem, sem necessidade de instalar Python, Node.js ou VS Code no aparelho.

**Etapa 1 — Abrir o ambiente**

1. Acesse o GitHub pelo navegador do celular.
2. Entre no repositório Entrelinhas.
3. Abra o GitHub Codespaces.
4. Aguarde o VS Code Web carregar.
5. Abra o terminal integrado.

**Etapa 2 — Iniciar a API**

No primeiro terminal:

```bash
cd /workspaces/Entrelinhas/api_biblioteca
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Na aba **Ports**, verifique se a porta 8000 está encaminhada e com visibilidade pública. Copie o endereço público gerado pelo Codespaces.

**Etapa 3 — Iniciar o aplicativo**

Abra um segundo terminal:

```bash
cd /workspaces/Entrelinhas/aplicativo_biblioteca
npm install
```

Configure o endereço público da API:

```bash
export EXPO_PUBLIC_API_URL="https://SEU-ENDERECO-DA-API"
```

Inicie o Expo com túnel:

```bash
npx expo start --tunnel ngrok
```

Aguarde a mensagem `Tunnel ready`.

**Etapa 4 — Abrir no Expo Go**

Como o Codespaces está sendo acessado pelo próprio celular, não é possível escanear com a câmera do aparelho um QR Code exibido na própria tela do celular.

1. Localize no terminal o endereço que começa com `exps://` e termina em `.exp.direct`.
2. Copie o endereço completo.
3. Abra o Expo Go.
4. Utilize a opção de inserir um endereço de desenvolvimento manualmente, quando disponível.
5. Cole o endereço e aguarde o carregamento do aplicativo.

Mantenha os dois terminais em execução enquanto utiliza o Entrelinhas.

### 4.3. Abrir no celular quando o VS Code está aberto no computador

Esse procedimento permite desenvolver no computador e visualizar o aplicativo diretamente no celular Android.

**Etapa 1 — Preparar o computador**

1. Abra o projeto Entrelinhas no GitHub Codespaces.
2. Inicie a API no primeiro terminal:

```bash
cd /workspaces/Entrelinhas/api_biblioteca
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. Confira se a porta 8000 está encaminhada e com visibilidade pública.
4. Copie o endereço público da API.

**Etapa 2 — Iniciar o Expo**

No segundo terminal:

```bash
cd /workspaces/Entrelinhas/aplicativo_biblioteca
export EXPO_PUBLIC_API_URL="https://SEU-ENDERECO-DA-API"
npx expo start --tunnel ngrok
```

Aguarde a geração do QR Code.

**Etapa 3 — Abrir no celular**

1. Instale ou abra o aplicativo **Expo Go** no Android.
2. Conecte o celular à internet.
3. Abra a opção de escanear QR Code no Expo Go.
4. Aponte a câmera para o QR Code exibido no terminal do VS Code.
5. Aguarde o aplicativo Entrelinhas carregar.

O computador executa o ambiente de desenvolvimento, enquanto o celular apresenta e executa o aplicativo pelo Expo Go.

**Importante:** mantenha o Codespaces aberto e os dois terminais em execução. Se o Expo ou a API forem encerrados, o aplicativo poderá deixar de carregar os dados.

## 5. Endereços e portas utilizadas

| Serviço | Porta | Finalidade |
|---|---:|---|
| FastAPI | 8000 | Disponibilizar os dados e operações da API |
| Expo / Metro | 8081 | Servir o aplicativo durante o desenvolvimento |
| Supabase PostgreSQL | Gerenciada pelo Supabase | Armazenar os dados na nuvem |

O endereço público da API pode mudar quando uma nova instância do Codespaces é criada. Por isso, é necessário conferir o endereço da porta 8000 e atualizar a variável `EXPO_PUBLIC_API_URL` quando necessário.

## 6. Solução de problemas

**O aplicativo abre, mas não aparecem os livros:**

- Verifique se a API está em execução.
- Confira se a porta 8000 está pública.
- Confira se `EXPO_PUBLIC_API_URL` contém o endereço correto da API.
- Verifique se o endpoint `/livros` retorna os dados.

**O Expo não consegue criar o túnel:**

Se aparecer uma mensagem informando que não foi possível criar o túnel, tente:

```bash
npx expo start --tunnel ngrok
```

**O aplicativo não carrega no Expo Go:**

- Verifique a conexão com a internet.
- Confirme se o terminal do Expo continua aberto.
- Confira se o endereço de desenvolvimento está correto.
- Tente recarregar o aplicativo.

**A API solicita uma senha:**

As operações administrativas de cadastro, edição e exclusão exigem a senha configurada na variável `BIBLIOTECA_ADMIN_PASSWORD` do arquivo `.env` da API.

## 7. Segurança e configuração

O arquivo `.env` contém informações privadas e não deve ser enviado ao GitHub.

O arquivo `.env.example` apresenta somente os nomes das variáveis necessárias, sem expor senhas ou credenciais reais.

As configurações principais da API são:

- `SUPABASE_DATABASE_URL`: endereço de conexão com o PostgreSQL do Supabase.
- `BIBLIOTECA_ADMIN_PASSWORD`: senha para operações administrativas.
- `BIBLIOTECA_CORS_ORIGINS`: origens autorizadas para acessar a API.

## 8. Tecnologias

- React Native e Expo / Expo Go;
- Python e FastAPI;
- SQLAlchemy (mapeamento objeto-relacional);
- Supabase PostgreSQL (banco de dados persistente na nuvem);
- psycopg (driver PostgreSQL);
- Pydantic (validação de dados);
- GitHub Codespaces (ambiente de desenvolvimento opcional).
