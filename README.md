# Entrelinhas — Biblioteca & Cultura

O **Entrelinhas** é um aplicativo de biblioteca digital desenvolvido com **React Native + Expo** e uma API em **Python + FastAPI**. O aplicativo apresenta livros, capas, sinopses e perfis biográficos dos autores. A área administrativa permite cadastrar, editar e excluir livros e autores, protegida por senha.

## Arquitetura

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

## Catálogo inicial

O catálogo de demonstração contém quatro autores e dois livros por autor (oito livros no total):

- **Clarice Lispector:** *A Hora da Estrela* e *Perto do Coração Selvagem*.
- **George Orwell:** *1984* e *A Revolução dos Bichos*.
- **Fiódor Dostoiévski:** *Crime e Castigo* e *Os Irmãos Karamázov*.
- **C. S. Lewis:** *O Leão, a Feiticeira e o Guarda-Roupa* e *Cartas de um Diabo a seu Aprendiz*.

As capas são carregadas por URLs externas. A disponibilidade das imagens depende do serviço de origem e da conexão com a internet.

## Estrutura do projeto

```text
Entrelinhas/
├── api_biblioteca/
│   ├── main.py                       # Endpoints FastAPI
│   ├── database.py                   # Conexão com Supabase PostgreSQL
│   ├── models.py                     # Tabelas autores e livros
│   ├── schemas.py                    # Validação dos dados
│   ├── catalogo.py                   # Biografias iniciais
│   ├── .env.example                  # Modelo de configuração (sem segredos)
│   ├── migrar_sqlite_para_supabase.py # Importação opcional do banco SQLite antigo
│   ├── biblioteca.db                 # Origem da migração; não é usado pela API
│   ├── requirements.txt
│   └── tests/
└── aplicativo_biblioteca/
    ├── App.js
    ├── index.js
    ├── app.json
    ├── package.json
    └── .env.example
```

## Requisitos

- Conta no [Supabase](https://supabase.com/);
- Python 3.10 ou superior;
- Node.js e npm;
- Git e acesso ao GitHub (para Codespaces, se necessário);
- Expo Go no celular para teste físico, ou navegador para teste web;
- Conexão com a internet.

---

# 1. Criar e configurar o banco Supabase

1. Acesse [https://supabase.com/dashboard](https://supabase.com/dashboard) e entre na sua conta.
2. Escolha **New project** e crie um projeto chamado, por exemplo, `entrelinhas`.
3. Escolha uma senha forte para o banco PostgreSQL e guarde-a em local seguro. **Essa senha é diferente da senha administrativa do aplicativo.**
4. Aguarde o projeto terminar de provisionar.
5. No painel do projeto, abra **Project Settings → Database**.
6. Localize **Connection string** e selecione o formato **URI**. Para uma API que mantém conexões abertas, prefira **Session pooler** (porta 5432), quando disponível.
7. Copie a URI e substitua o marcador de senha pela senha que você criou. Se a senha tiver caracteres especiais (por exemplo `@`, `#`, `/` ou `:`), use a versão URL-encoded desses caracteres.

A URI tem formato semelhante a este (é apenas um exemplo, não copie os valores):

```text
postgresql://postgres.PROJECT_REF:SUA_SENHA@aws-0-REGIAO.pooler.supabase.com:5432/postgres?sslmode=require
```

Não use a `anon key` nem a `service_role key` como senha de conexão. A API usa a conexão PostgreSQL do servidor. Não coloque a URI, a senha do banco ou chaves administrativas no `App.js`, no Expo ou em repositório público.

# 2. Configurar a API

Entre na pasta `api_biblioteca`:

```bash
cd api_biblioteca
```

Crie um arquivo chamado `.env` copiando `.env.example`. O `.env` é local e está ignorado pelo Git:

- Windows PowerShell: `Copy-Item .env.example .env`
- macOS/Linux/Codespaces: `cp .env.example .env`

Abra `api_biblioteca/.env` e substitua `SUPABASE_DATABASE_URL` pela URI copiada do painel Supabase. Defina também uma senha própria em `BIBLIOTECA_ADMIN_PASSWORD` para proteger o cadastro, a edição e a exclusão na área administrativa.

Exemplo ilustrativo:

```env
SUPABASE_DATABASE_URL=postgresql://postgres.PROJECT_REF:SENHA@HOST.pooler.supabase.com:5432/postgres?sslmode=require
BIBLIOTECA_ADMIN_PASSWORD=uma-senha-forte-e-unica
BIBLIOTECA_CORS_ORIGINS=http://localhost:8081,http://127.0.0.1:8081,http://localhost:8082,http://127.0.0.1:8082
```

Instale as dependências e inicie a API:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux/Codespaces: `source .venv/bin/activate`

Depois execute:

```bash
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Na primeira inicialização, a API cria as tabelas `autores` e `livros` no Supabase e insere o catálogo de demonstração caso ainda não existam registros. Não é necessário executar SQL manualmente no editor do Supabase.

Confira no navegador:

- `http://127.0.0.1:8000/` — status da API;
- `http://127.0.0.1:8000/livros` — livros;
- `http://127.0.0.1:8000/autores` — autores;
- `http://127.0.0.1:8000/docs` — documentação interativa da API.

## 2.1. Importar os dados do SQLite antigo (opcional)

O ZIP mantém `api_biblioteca/biblioteca.db` com os registros locais existentes no momento da migração. Se você quiser levar esses registros para o Supabase, faça a importação **antes da primeira inicialização normal da API**, pois a API cria o catálogo inicial quando encontra o banco vazio.

Com `api_biblioteca/.env` configurado e as dependências instaladas, execute dentro da pasta `api_biblioteca`:

```bash
python migrar_sqlite_para_supabase.py
```

O script copia autores e livros preservando os IDs e os vínculos, não apaga nem altera o SQLite e só aceita um Supabase vazio para evitar duplicações ou sobrescrita acidental. Se você já iniciou a API e ela inseriu o catálogo no Supabase, não execute o script: nesse caso, os dados de demonstração já foram criados. Faça backup antes de qualquer migração manual.

# 3. Configurar o aplicativo Expo

O aplicativo continua consumindo a API, sem conexão direta com o Supabase. Abra `aplicativo_biblioteca/.env.example`, crie um arquivo `.env` na mesma pasta e informe a URL pública/acessível da API.

**Expo Web no mesmo computador que executa a API:**

```env
EXPO_PUBLIC_API_URL=http://127.0.0.1:8000
```

**Celular físico na mesma rede Wi-Fi do computador:** use o IPv4 do computador, por exemplo:

```env
EXPO_PUBLIC_API_URL=http://192.168.0.10:8000
```

**GitHub Codespaces:** use o endereço encaminhado/publicado da porta 8000, por exemplo:

```env
EXPO_PUBLIC_API_URL=https://NOME-DO-CODESPACE-8000.app.github.dev
```

O endereço do exemplo é fictício. Copie o endereço real exibido no painel **Ports** do seu Codespace. Não acrescente `/` no final.

Instale e inicie o aplicativo:

```bash
cd aplicativo_biblioteca
npm ci
npx expo start --tunnel ngrok -c
```

Mantenha a API em execução no primeiro terminal e o Expo no segundo. Abra o projeto pelo Expo Go usando o QR code ou a URL `exp://` apresentada pelo Expo. Para o navegador no computador, use `npx expo start --web`.

# 4. Executar pelo celular com GitHub Codespaces + Expo Go

Este fluxo permite usar o navegador do celular para acessar o VS Code Web e o Expo Go no mesmo aparelho.

1. Abra seu repositório no GitHub e acesse **Code → Codespaces** para criar/abrir um Codespace.
2. No terminal do Codespaces, entre na pasta `api_biblioteca`, crie o `.env` a partir do `.env.example`, preencha a conexão Supabase e instale as dependências seguindo a seção 2.
3. Inicie a API com `uvicorn main:app --host 0.0.0.0 --port 8000`.
4. Na aba **Ports**, encaminhe a porta `8000` e ajuste sua visibilidade para **Public** se o acesso do Expo Go precisar ocorrer pela internet. Copie o endereço público real.
5. Em outro terminal, entre em `aplicativo_biblioteca`, crie o `.env` com `EXPO_PUBLIC_API_URL` igual ao endereço público da porta 8000 e execute `npm ci`.
6. Inicie `npx expo start --tunnel ngrok -c` e abra a URL `exp://` no Expo Go.
7. Mantenha os dois terminais ativos. A API precisa estar em execução para o aplicativo consultar e alterar os dados.

Se a biblioteca não carregar, teste primeiro o endereço público da API acrescentando `/livros` e `/autores`. Confira também se o `.env` do aplicativo aponta para a porta 8000 correta e reinicie o Expo depois de alterar o `.env`.

# 5. Área administrativa e segurança

A senha administrativa é configurada no servidor por `BIBLIOTECA_ADMIN_PASSWORD`. O valor de demonstração que existia no código não deve ser usado em uma implantação pública. A senha não é a senha do Supabase. As rotas de criação, atualização e exclusão continuam protegidas pelo cabeçalho HTTP `X-Admin-Password`.

A URI PostgreSQL deve existir somente no `.env` da API, nunca no aplicativo. Não publique o `.env`, não envie credenciais em capturas de tela e não coloque a senha do banco no GitHub. Para uso público real, configure também HTTPS e uma política de autenticação administrativa apropriada; a senha compartilhada deste projeto é uma proteção didática, não um sistema completo de gestão de usuários.

# 6. Endpoints principais

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/livros` | Listar livros |
| GET | `/livros/{id}` | Consultar um livro |
| POST | `/livros` | Cadastrar livro (admin) |
| PUT | `/livros/{id}` | Atualizar livro (admin) |
| DELETE | `/livros/{id}` | Excluir livro (admin) |
| GET | `/autores` | Listar autores |
| GET | `/autores/{autor_id}` | Consultar autor |
| POST | `/autores` | Cadastrar autor (admin) |
| PUT | `/autores/{autor_id}` | Atualizar autor (admin) |
| DELETE | `/autores/{autor_id}` | Excluir autor (admin) |
| GET | `/autores/{autor_id}/livros` | Listar obras de um autor |
| POST | `/admin/verificar` | Validar senha administrativa |

# 7. Testes

Os testes automatizados usam um SQLite temporário isolado, apenas como banco de teste, e não acessam nem alteram o Supabase:

```bash
cd api_biblioteca
pip install -r requirements.txt
pytest -q
```

Para validar a integração real, inicie a API apontando para o Supabase e teste listagem, consulta, cadastro, atualização e exclusão pelo aplicativo e pela documentação `/docs`. Confirme que os dados continuam no Supabase após reiniciar a API e que aparecem ao abrir o aplicativo em outro dispositivo configurado para a mesma URL da API.

# 8. Tecnologias

- React Native e Expo / Expo Go;
- Python e FastAPI;
- SQLAlchemy (mapeamento objeto-relacional);
- Supabase PostgreSQL (banco de dados persistente na nuvem);
- psycopg (driver PostgreSQL);
- Pydantic (validação de dados);
- GitHub Codespaces (ambiente de desenvolvimento opcional).

## Observação para o relatório do trabalho

Descreva o Supabase como o serviço de banco de dados PostgreSQL em nuvem. A comunicação do aplicativo com os dados é realizada por requisições HTTP à API FastAPI; a API utiliza SQLAlchemy e o driver psycopg para acessar o PostgreSQL. O SQLite aparece somente como arquivo de origem opcional da migração e como banco temporário dos testes automatizados.
