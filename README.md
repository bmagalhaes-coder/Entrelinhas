# Entrelinhas — Biblioteca & Cultura

O **Entrelinhas** é um aplicativo de biblioteca digital desenvolvido com **React Native + Expo** e uma API em **Python + FastAPI**. O aplicativo apresenta livros, capas, sinopses e perfis biográficos dos autores. A área administrativa permite cadastrar, editar e excluir livros e autores, protegida por senha.

## Como executar o aplicativo pelo navegador do computador

1. Abra o repositório no GitHub pelo link enviado.
2. Clique em **Code**.
3. Copie o link que aparecer.
4. Abra o **VS Code**.
5. Cole o link na barra de pesquisa superior (para clonar o repositório).
6. Crie um arquivo `.env` dentro da pasta `api_biblioteca`.
7. Cole o código abaixo dentro do arquivo `.env`:

```env
# Senha que permite usar o banco de dados
# Mostrar a senha do banco de dados não é algo seguro, mas como esse projeto não
# vai ser realmente utilizado decidimos colocar aqui para facilitar o seu acesso
SUPABASE_DATABASE_URL=postgresql://postgres.eujvdavyoetmjykoameq:ECUsvAxtEZGQbiT0@aws-1-us-east-2.pooler.supabase.com:5432/postgres

# Senha solicitada pela área administrativa do aplicativo
# Caso queira alterar basta editar o texto após a igualdade
BIBLIOTECA_ADMIN_PASSWORD=b123

# Origens locais do Expo Web
BIBLIOTECA_CORS_ORIGINS=http://localhost:8081,http://127.0.0.1:8081,http://localhost:8082,http://127.0.0.1:8082
```

8. Se estiver utilizando uma rede institucional, saia dela. De preferência, conecte-se ao roteador do celular ou a alguma outra rede com boa conexão à internet.
9. Abra um terminal **PowerShell** e digite os comandos abaixo:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
cd api_biblioteca
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

10. A API estará em execução na porta `8000`. Para verificar seu funcionamento e visualizar a documentação dos endpoints, basta abrir no navegador: `http://127.0.0`
11. Abra um segundo terminal **PowerShell** e digite os comandos abaixo:

```powershell
cd aplicativo_biblioteca
npm install
$env:EXPO_PUBLIC_API_URL="http://127.0.0.1:8000"
npx expo start
```
*(Após iniciar o Expo, pressione a tecla `W` no terminal para abrir no navegador).*

12. Caso as dependências específicas para execução Web ainda não estejam instaladas, execute o comando abaixo, pressione `Ctrl + C` após a instalação e depois pressione `W` novamente:

```powershell
npx expo install react-dom react-native-web
```

13. Teste o aplicativo à vontade! A senha administrativa padrão é `b123`, mas pode ser alterada no arquivo `.env`.

---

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
