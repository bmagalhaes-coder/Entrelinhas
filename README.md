# Entrelinhas — Biblioteca & Cultura

O **Entrelinhas** é um aplicativo de biblioteca digital desenvolvido com **React Native + Expo** e uma API em **Python + FastAPI**. O aplicativo apresenta livros, capas, sinopses e perfis biográficos dos autores. A área administrativa permite cadastrar, editar e excluir livros e autores, protegida por senha.

## Catálogo inicial

O catálogo de demonstração contém exatamente quatro autores e dois livros por autor (oito livros no total):

- **Clarice Lispector:** *A Hora da Estrela* e *Perto do Coração Selvagem*.
- **George Orwell:** *1984* e *A Revolução dos Bichos*.
- **Fiódor Dostoiévski:** *Crime e Castigo* e *Os Irmãos Karamázov*.
- **C. S. Lewis:** *O Leão, a Feiticeira e o Guarda-Roupa* e *Cartas de um Diabo a seu Aprendiz*.

As capas são carregadas por URLs do Open Library. A disponibilidade das imagens depende do serviço externo e da conexão com a internet.

## Estrutura do projeto

```text
Entrelinhas/
├── api_biblioteca/       # API FastAPI, modelos, schemas, SQLite e testes
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── catalogo.py
│   ├── biblioteca.db
│   └── requirements.txt
└── aplicativo_biblioteca/ # Aplicativo Expo / React Native
    ├── App.js
    ├── index.js
    ├── app.json
    ├── package.json
    └── .env.example
```

## Requisitos

- Git e acesso ao GitHub;
- Node.js e npm;
- Python 3.10 ou superior;
- Expo Go no celular para teste físico, ou navegador para teste web;
- Conexão com a internet para baixar dependências e capas.

---

# Tutorial A — abrir no celular com GitHub Codespaces + Expo Go (um único celular)

Este fluxo usa o navegador do próprio celular para acessar o GitHub Codespaces e o aplicativo Expo Go instalado no mesmo aparelho. Não exige computador nem conta Expo. O Codespaces/GitHub exige autenticação GitHub.

### 1. Abrir o repositório no Codespaces

1. No navegador do celular, abra o repositório no GitHub.
2. Toque em **Code → Codespaces** e crie/abra um Codespace.
3. Abra o terminal integrado do VS Code Web.
4. Se o repositório já estiver aberto, entre na pasta do projeto; ajuste o caminho se o nome da pasta for diferente.

```bash
cd /workspaces/Entrelinhas
```

### 2. Preparar e iniciar a API

Abra um terminal para a API: 

```bash
cd /workspaces/Entrelinhas/api_biblioteca
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 2.1. Se a porta 8000 não aparecer no painel

Em alguns Codespaces, a porta não é encaminhada automaticamente. Nesse caso, adicione-a manualmente:

1. No VS Code Web, abra o menu **☰** e entre em **Terminal → Portas** (em algumas versões, a aba aparece na parte inferior, ao lado de Terminal).
2. Na área de Portas, toque em **Encaminhar uma Porta** (*Forward a Port*). Se essa opção não estiver visível, abra o menu de três pontos (`...`) do painel Portas e escolha **Encaminhar uma Porta**.
3. Digite `8000` e confirme. A porta deve aparecer na lista.
4. Na linha da porta `8000`, abra o menu de contexto e altere **Visibilidade** para **Pública**. Se for solicitado, confirme a alteração.
5. Aguarde o endereço encaminhado aparecer na coluna **Endereço Local** (*Forwarded Address*). Copie esse endereço.

Se estiver usando a interface móvel do navegador e não conseguir localizar a aba, ative **Versão para computador** no menu do navegador e recarregue o Codespace. Confira também se o terminal da API continua ativo e se o comando `uvicorn` foi iniciado sem erros; a porta só poderá receber a API enquanto esse processo estiver em execução.

O endereço público terá formato semelhante a `https://NOME-DO-CODESPACE-8000.app.github.dev`. Abra-o no navegador: a raiz deve responder `API da Biblioteca funcionando!`. Se o Codespaces pedir autenticação ou autorização para tornar a porta pública, conclua essa etapa com a conta GitHub proprietária do ambiente.


### 3. Configurar e iniciar o Expo

Abra um segundo terminal (não encerre o terminal da API):

```bash
cd /workspaces/Entrelinhas/aplicativo_biblioteca
npm ci
```

Crie o `.env` usando o endereço público real da porta 8000 (substitua o exemplo):

```bash
echo "EXPO_PUBLIC_API_URL=https://NOME-DO-CODESPACE-8000.app.github.dev" > .env
```

Inicie o Expo com o túnel ngrok fornecido pelo Expo CLI:

```bash
npx expo start --tunnel ngrok -c
```

Aguarde aparecer **Tunnel connected** e **Tunnel ready**. O terminal mostrará um endereço semelhante a `exp://...exp.direct`.

### 4. Abrir no Expo Go no mesmo celular

1. Copie o endereço `exp://...` exibido pelo terminal (não use o endereço `http://localhost:8081`).
2. Abra o Expo Go no mesmo celular.
3. Use a opção para inserir uma URL manualmente (*Enter URL manually*) e cole o endereço `exp://`.
4. Mantenha os dois terminais do Codespaces ativos: a API na porta 8000 e o Metro/Expo no outro terminal.

**Se a biblioteca não carregar:** confirme que a porta 8000 está pública, que o endereço no `.env` é exatamente o endereço atual da porta 8000 e que a API está ativa. Teste no navegador `https://SEU-ENDERECO-8000.app.github.dev/livros` e `/autores`. Depois reinicie o Expo com `npx expo start --tunnel ngrok -c`. O endereço do túnel Expo pode mudar quando o servidor é reiniciado; use sempre o endereço mais recente.

---

# Tutorial B — abrir no PC usando VS Code, GitHub e navegador

Este modo executa o aplicativo no navegador do computador, sem Android Studio ou emulador Android. O navegador funciona como destino web do Expo.

### 1. Clonar o repositório

No terminal do VS Code (ou no terminal integrado):

```bash
git clone URL_DO_REPOSITORIO
cd Entrelinhas
```

Substitua `URL_DO_REPOSITORIO` pelo endereço HTTPS ou SSH do seu repositório GitHub.

### 2. Iniciar a API

Em um terminal do VS Code:

```bash
cd api_biblioteca
python -m venv .venv
```

Ative o ambiente virtual:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Instale e inicie:

```bash
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Iniciar o aplicativo web

Em outro terminal do VS Code:

```bash
cd aplicativo_biblioteca
npm ci
```

Crie o arquivo `.env` com o endereço local da API:

```bash
echo "EXPO_PUBLIC_API_URL=http://127.0.0.1:8000" > .env
```

Inicie o Expo para web:

```bash
npx expo start --web
```

Abra no navegador o endereço local indicado pelo Expo, normalmente `http://localhost:8081`. Deixe os dois terminais ativos enquanto testa.

**Observação sobre CORS:** a API já permite as origens locais `localhost` e `127.0.0.1` nas portas 8081 e 8082. Se o Expo escolher outra porta, inclua essa origem na variável `BIBLIOTECA_CORS_ORIGINS` antes de iniciar a API.

---

## Área administrativa

A senha inicial de demonstração é `biblioteca123`. Para alterar, defina a variável de ambiente `BIBLIOTECA_ADMIN_PASSWORD` antes de iniciar a API. Em ambiente público, use uma senha forte e não publique credenciais.

A administração possui abas separadas para **Livros** e **Autores**. O botão `×` no cabeçalho fecha o painel.

## Banco de dados e catálogo

A API usa SQLite por padrão e cria/atualiza as tabelas ao iniciar. O arquivo `api_biblioteca/biblioteca.db` acompanha o catálogo inicial deste projeto. Se estiver reutilizando um banco antigo com dados anteriores, faça uma cópia de segurança e recrie o banco para aplicar o catálogo limpo de demonstração: pare a API e remova `api_biblioteca/biblioteca.db`; ao iniciar novamente, a API criará as tabelas e cadastrará os oito livros e quatro autores iniciais. **Isso apaga os registros locais antigos**, portanto só faça se quiser realmente reiniciar o catálogo.

## Testes da API

```bash
cd api_biblioteca
pip install -r requirements.txt
pytest -q
```

## Tecnologias

- React Native e Expo;
- FastAPI;
- SQLAlchemy;
- SQLite;
- Pydantic;
- Expo Go para execução em dispositivo físico.
