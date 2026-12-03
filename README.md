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
## 4. Segurança e configuração

O arquivo `.env` contém informações privadas e não deve ser enviado ao GitHub.

O arquivo `.env.example` apresenta somente os nomes das variáveis necessárias, sem expor senhas ou credenciais reais.

As configurações principais da API são:

- `SUPABASE_DATABASE_URL`: endereço de conexão com o PostgreSQL do Supabase.
- `BIBLIOTECA_ADMIN_PASSWORD`: senha para operações administrativas.
- `BIBLIOTECA_CORS_ORIGINS`: origens autorizadas para acessar a API.

## 5. Tecnologias

- React Native e Expo / Expo Go;
- Python e FastAPI;
- SQLAlchemy (mapeamento objeto-relacional);
- Supabase PostgreSQL (banco de dados persistente na nuvem);
- psycopg (driver PostgreSQL);
- Pydantic (validação de dados);
- GitHub Codespaces (ambiente de desenvolvimento opcional).
