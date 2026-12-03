import os
import secrets

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

import database
import models
import schemas
from catalogo import AUTORES_INICIAIS


# Criar as tabelas do banco de dados
database.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="API da Biblioteca")


# Senha administrativa
# Para alterar, configure a variável de ambiente BIBLIOTECA_ADMIN_PASSWORD.
SENHA_ADMIN = os.getenv(
    "BIBLIOTECA_ADMIN_PASSWORD",
    "biblioteca123"
)


# Verificar a senha enviada pelo aplicativo
def verificar_admin(
    senha: str | None = Header(
        default=None,
        alias="X-Admin-Password"
    )
):
    if senha is None or not secrets.compare_digest(senha, SENHA_ADMIN):
        raise HTTPException(
            status_code=401,
            detail="Senha administrativa incorreta."
        )

    return True


# Permitir comunicação com o aplicativo no navegador
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("BIBLIOTECA_CORS_ORIGINS", "http://localhost:8081,http://127.0.0.1:8081,http://localhost:8082,http://127.0.0.1:8082").split(",") if o.strip()],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3})(:\d+)?$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Disponibilizar uma sessão do banco de dados
def obter_banco():
    yield from database.get_db()


# Verificar a senha antes de liberar o acesso administrativo
@app.post("/admin/verificar")
def verificar_senha_admin(
    autorizado: bool = Depends(verificar_admin)
):
    return {
        "mensagem": "Acesso administrativo autorizado."
    }


# Livros iniciais
livros_iniciais = [{'titulo': 'A Hora da Estrela',
  'autor': 'Clarice Lispector',
  'ano': 1977,
  'categoria': 'Romance brasileiro',
  'imagem_url': 'https://storage-aws-production.publica.la/bookwire-brazil/issues/2023/05/4VHKm0N1vA0IVImR/27f82560-ff30-4d10-84e5-bac9af250099_cover.jpg',
  'sinopse': 'Macabéa, uma jovem alagoana que trabalha como datilógrafa no Rio de Janeiro, leva uma vida de '
             'privações quase sem perceber a própria precariedade. Divide um quarto com outras moças, '
             'alimenta-se mal, escuta a Rádio Relógio e encontra pequenos prazeres em uma rotina que '
             'raramente lhe oferece escolhas. Seu namoro com Olímpico, também migrante nordestino, revela '
             'expectativas muito diferentes: ele deseja ascender socialmente, enquanto ela mal consegue '
             'formular seus desejos. A história é contada por Rodrigo S. M., narrador que interrompe a '
             'narrativa para questionar sua responsabilidade ao representar uma pessoa tão invisibilizada. O '
             'romance articula pobreza, migração, linguagem e o desconforto de olhar para uma existência que '
             'a sociedade costuma ignorar.'},
 {'titulo': 'Perto do Coração Selvagem',
  'autor': 'Clarice Lispector',
  'ano': 1943,
  'categoria': 'Romance psicológico',
  'imagem_url': 'https://m.media-amazon.com/images/I/81e94f06FcL._UF1000,1000_QL80_.jpg',
  'sinopse': 'Primeiro romance de Clarice Lispector, acompanha Joana desde a infância até a vida adulta por '
             'meio de lembranças, sensações e pensamentos que não seguem uma ordem cronológica convencional. '
             'Órfã ainda menina, ela cresce entre a tia, o professor e, mais tarde, o marido Otávio, sem '
             'conseguir acomodar sua inquietação às expectativas de comportamento feminino. Em vez de '
             'organizar a personagem por acontecimentos externos, a narrativa mergulha em sua consciência: '
             'desejos contraditórios, percepção aguda do mundo, solidão e necessidade de liberdade. A '
             'linguagem fragmentada aproxima o leitor do movimento íntimo do pensamento e faz do livro uma '
             'investigação sobre identidade, autonomia e a dificuldade de viver segundo formas sociais '
             'prontas.'},
 {'titulo': '1984',
  'autor': 'George Orwell',
  'ano': 1949,
  'categoria': 'Distopia política',
  'imagem_url': 'https://d1b6q258gtjyuy.cloudfront.net/Custom/Content/Products/01/98/0198_1984-george-orwell-p1647-p198_l6_638584485259583519.webp',
  'sinopse': 'Winston Smith vive em uma Londres dominada pelo Partido, onde o Grande Irmão parece observar '
             'cada gesto. Funcionário do Ministério da Verdade, ele altera jornais e documentos antigos para '
             'que o passado corresponda à versão oficial do governo. A vigilância não se limita às ruas: '
             'alcança a intimidade, as relações afetivas e até os pensamentos, enquanto a Novilíngua reduz '
             'as possibilidades de formular ideias consideradas perigosas. Ao iniciar um diário e '
             'aproximar-se de Julia, Winston tenta preservar uma experiência individual diante de um sistema '
             'que exige obediência absoluta. Orwell constrói uma distopia sobre propaganda, apagamento da '
             'memória, manipulação da linguagem e o poder de definir aquilo que uma sociedade pode '
             'reconhecer como verdadeiro.'},
 {'titulo': 'A Revolução dos Bichos',
  'autor': 'George Orwell',
  'ano': 1945,
  'categoria': 'Fábula política',
  'imagem_url': 'https://m.media-amazon.com/images/I/91BsZhxCRjL._AC_UF1000,1000_QL80_.jpg',
  'sinopse': 'Na Granja do Solar, os animais expulsam o proprietário humano depois de ouvirem o velho Major '
             'defender uma vida livre da exploração. Liderados inicialmente pelos porcos, estabelecem regras '
             'que prometem igualdade e trabalho compartilhado. A disputa entre Napoleão e Bola-de-Neve, '
             'porém, transforma a organização coletiva em uma luta pelo controle da fazenda. Com o passar do '
             'tempo, os novos dirigentes acumulam privilégios, alteram os mandamentos e recorrem à '
             'propaganda para justificar decisões que contradizem os ideais da revolta. A trajetória do '
             'cavalo Sansão e dos demais animais revela como medo, desinformação e concentração de poder '
             'podem reproduzir a opressão sob novas figuras. A narrativa é uma sátira ao autoritarismo e à '
             'corrupção de projetos revolucionários.'},
 {'titulo': 'Crime e Castigo',
  'autor': 'Fiódor Dostoiévski',
  'ano': 1866,
  'categoria': 'Romance psicológico',
  'imagem_url': 'https://acdn-us.mitiendanube.com/stores/005/000/047/products/f330279a5962f90b9425862740618157-602cb4404ddaa25f0717407690411584-1024-1024.webp',
  'sinopse': 'Em São Petersburgo, o ex-estudante Rodion Raskólnikov vive em um quarto miserável e se '
             'convence de que certas pessoas extraordinárias teriam o direito de ultrapassar a moral comum '
             'em nome de um objetivo maior. Para testar essa teoria, comete um assassinato que imaginava '
             'justificar racionalmente, mas passa a ser consumido por febre, medo, culpa e isolamento. A '
             'investigação conduzida pelo juiz Porfíri Petrovitch se transforma em um duelo psicológico, '
             'enquanto a presença de Sônia Marmieládova oferece a Raskólnikov uma possibilidade de '
             'reconhecimento do sofrimento alheio. Dostoiévski examina a distância entre ideias abstratas e '
             'responsabilidade concreta, construindo um romance intenso sobre consciência, pobreza, orgulho, '
             'compaixão e redenção.'},
 {'titulo': 'Noites Brancas',
  'autor': 'Fiódor Dostoiévski',
  'ano': 1848,
  'categoria': 'Novela curta',
  'imagem_url': 'https://a-static.mlcdn.com.br/450pxx450px/livro-noites-brancas/magazineluiza/227193700/7381a75c12ec254752f51821bb2ab936.jpg',
  'sinopse': ('Sob o céu iluminado das "noites brancas" de São Petersburgo (quando o sol mal se põe e a '
             'cidade parece suspensa entre o dia e o sonho), dois corações solitários se encontram por acaso à beira '
             'de um canal: ele, um jovem sonhador acostumado a viver de fantasias e a observar a vida pela janela; ela, '
             'Nástienka, uma moça sensível que chora enquanto espera, com fé silenciosa, o retorno de um grande amor. '
             'Ao longo de quatro noites mágicas e efêmeras, os dois despem a alma um para o outro, compartilhando segredos, '
             'memórias e esperanças, e entre caminhadas, promessas e a doçura de finalmente serem compreendidos, nasce um '
             'sentimento delicado e arrebatador — capaz de transformar um instante fugaz em uma lembrança para toda a vida, '
             'ainda que a realidade insista em despertá-los desse sonho.')},
 {'titulo': 'As Crônicas de Nárnia: O Leão, a Feiticeira e o Guarda-Roupa',
  'autor': 'C. S. Lewis',
  'ano': 1950,
  'categoria': 'Fantasia',
  'imagem_url': 'https://m.media-amazon.com/images/I/A1N4iMuqIRL._UF1000,1000_QL80_.jpg',
  'sinopse': 'Durante a Segunda Guerra Mundial, os irmãos Pedro, Susana, Edmundo e Lúcia são enviados para '
             'uma casa no campo. Ao explorar um guarda-roupa, Lúcia encontra passagem para Nárnia, um mundo '
             'preso ao inverno provocado pela Feiticeira Branca. Quando os quatro irmãos chegam àquele '
             'território, descobrem que a presença do leão Aslan anuncia a possibilidade de libertação, mas '
             'também exige coragem e escolhas difíceis. A aventura combina criaturas mitológicas, jornadas e '
             'conflitos familiares para tratar de tentação, traição, perdão e sacrifício. Lewis constrói um '
             'universo de fantasia acessível a leitores jovens sem abandonar questões morais e simbólicas '
             'que dão profundidade à narrativa.'},
 {'titulo': 'Cartas de um Diabo a seu Aprendiz',
  'autor': 'C. S. Lewis',
  'ano': 1942,
  'categoria': 'Sátira filosófica',
  'imagem_url': 'https://m.media-amazon.com/images/I/91w74bA251L.jpg',
  'sinopse': 'O livro é formado por cartas fictícias de Fitafuso, um demônio experiente, ao sobrinho '
             'Vermebile, encarregado de desviar um jovem humano de uma vida virtuosa. Em vez de apresentar '
             'uma narrativa contínua, Lewis usa o formato epistolar para observar hábitos cotidianos, '
             'vaidade, ressentimento, distração, relações familiares e práticas religiosas. O humor nasce da '
             'inversão de perspectiva: aquilo que os demônios consideram estratégias eficazes permite ao '
             'leitor reconhecer pequenas tentações e autoenganos humanos. Publicada inicialmente em '
             'capítulos durante a Segunda Guerra Mundial, a obra combina sátira social, reflexão moral e '
             'teologia cristã, convidando à atenção sobre as escolhas aparentemente insignificantes que '
             'moldam o caráter.'}]


# Inserir livros novos e atualizar as imagens dos livros existentes
def inicializar_banco():
    db = database.SessionLocal()

    try:
        for dados_livro in livros_iniciais:
            livro_existente = db.query(models.Livro).filter(
                models.Livro.titulo == dados_livro["titulo"]
            ).first()

            if livro_existente is None:
                novo_livro = models.Livro(**dados_livro)
                db.add(novo_livro)

            else:
                if not livro_existente.imagem_url:
                    livro_existente.imagem_url = dados_livro["imagem_url"]
                if not livro_existente.sinopse or len(livro_existente.sinopse) < 180:
                    livro_existente.sinopse = dados_livro["sinopse"]

        # Criar fichas editoriais dos autores e relacionar livros já existentes.
        for nome, ficha in AUTORES_INICIAIS.items():
            autor_obj = db.query(models.Autor).filter(func.lower(models.Autor.nome) == nome.lower()).first()
            if autor_obj is None:
                autor_obj = models.Autor(nome=nome, **ficha)
                db.add(autor_obj)
                db.flush()
            else:
                if not autor_obj.biografia or len(autor_obj.biografia) < 180:
                    autor_obj.biografia = ficha["biografia"]
                autor_obj.nacionalidade = autor_obj.nacionalidade or ficha["nacionalidade"]
                autor_obj.nascimento = autor_obj.nascimento or ficha["nascimento"]
                autor_obj.falecimento = autor_obj.falecimento or ficha["falecimento"]
                if not autor_obj.imagem_url and ficha.get("imagem_url"):
                    autor_obj.imagem_url = ficha["imagem_url"]

        db.flush()
        for livro in db.query(models.Livro).all():
            autor_obj = db.query(models.Autor).filter(func.lower(models.Autor.nome) == livro.autor.lower()).first()
            if autor_obj:
                livro.autor_id = autor_obj.id

        db.commit()

    finally:
        db.close()


# Executar a inicialização do banco
inicializar_banco()


# Rota inicial
@app.get("/")
def inicio():
    return {
        "mensagem": "API da Biblioteca funcionando!"
    }


# GET - Listar todos os livros
@app.get("/livros")
def listar_livros(db: Session = Depends(obter_banco)):
    livros = db.query(models.Livro).all()

    return {
        "livros": livros
    }


# GET - Buscar livro pelo ID
@app.get("/livros/{id}")
def buscar_livro(id: int, db: Session = Depends(obter_banco)):
    livro = db.query(models.Livro).filter(
        models.Livro.id == id
    ).first()

    if livro is None:
        raise HTTPException(
            status_code=404,
            detail="Livro não encontrado"
        )

    return livro


# GET - Listar autores
@app.get("/autores")
def listar_autores(db: Session = Depends(obter_banco)):
    autores = db.query(models.Autor).order_by(models.Autor.nome.asc()).all()
    return {"autores": [{
        "id": a.id, "nome": a.nome, "nacionalidade": a.nacionalidade,
        "nascimento": a.nascimento, "falecimento": a.falecimento,
        "imagem_url": a.imagem_url, "biografia": a.biografia,
        "quantidade_livros": len(a.livros)
    } for a in autores]}


@app.post("/autores", status_code=201)
def criar_autor(dados: schemas.AutorCreate, db: Session = Depends(obter_banco), autorizado: bool = Depends(verificar_admin)):
    existente = db.query(models.Autor).filter(func.lower(models.Autor.nome) == dados.nome.lower()).first()
    if existente:
        raise HTTPException(status_code=409, detail="Já existe um autor com esse nome.")
    autor = models.Autor(**dados.model_dump())
    db.add(autor)
    db.commit()
    db.refresh(autor)
    return {"id": autor.id, "nome": autor.nome, "nacionalidade": autor.nacionalidade, "nascimento": autor.nascimento, "falecimento": autor.falecimento, "imagem_url": autor.imagem_url, "biografia": autor.biografia, "quantidade_livros": 0}


@app.put("/autores/{autor_id}")
def atualizar_autor(autor_id: int, dados: schemas.AutorCreate, db: Session = Depends(obter_banco), autorizado: bool = Depends(verificar_admin)):
    autor = db.query(models.Autor).filter(models.Autor.id == autor_id).first()

    if autor is None:
        raise HTTPException(status_code=404, detail="Autor não encontrado.")

    duplicado = db.query(models.Autor).filter(
        func.lower(models.Autor.nome) == dados.nome.lower(),
        models.Autor.id != autor_id
    ).first()

    if duplicado:
        raise HTTPException(status_code=409, detail="Já existe outro autor com esse nome.")

    nome_antigo = autor.nome

    for campo, valor in dados.model_dump().items():
        setattr(autor, campo, valor)

    # Ao editar o perfil, ele deixa de ser considerado genérico.
    autor.generico = False

    if nome_antigo != autor.nome:
        db.query(models.Livro).filter(
            models.Livro.autor_id == autor_id
        ).update(
            {models.Livro.autor: autor.nome},
            synchronize_session=False
        )

    db.commit()
    db.refresh(autor)

    return {
        "id": autor.id,
        "nome": autor.nome,
        "nacionalidade": autor.nacionalidade,
        "nascimento": autor.nascimento,
        "falecimento": autor.falecimento,
        "imagem_url": autor.imagem_url,
        "biografia": autor.biografia,
        "quantidade_livros": len(autor.livros)
    }


@app.delete("/autores/{autor_id}")
def excluir_autor(autor_id: int, db: Session = Depends(obter_banco), autorizado: bool = Depends(verificar_admin)):
    autor = db.query(models.Autor).filter(models.Autor.id == autor_id).first()
    if autor is None:
        raise HTTPException(status_code=404, detail="Autor não encontrado.")
    quantidade = db.query(models.Livro).filter(models.Livro.autor_id == autor_id).count()
    if quantidade:
        raise HTTPException(status_code=409, detail=f"Não é possível excluir: este autor está vinculado a {quantidade} livro(s). Remova ou reassocie os livros primeiro.")
    db.delete(autor)
    db.commit()
    return {"mensagem": "Autor excluído com sucesso."}


@app.get("/autores/{autor_id}")
def buscar_autor(autor_id: int, db: Session = Depends(obter_banco)):
    autor_obj = db.query(models.Autor).filter(models.Autor.id == autor_id).first()
    if autor_obj is None:
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    return {
        "id": autor_obj.id, "nome": autor_obj.nome,
        "nacionalidade": autor_obj.nacionalidade, "nascimento": autor_obj.nascimento,
        "falecimento": autor_obj.falecimento, "imagem_url": autor_obj.imagem_url,
        "biografia": autor_obj.biografia, "quantidade_livros": len(autor_obj.livros)
    }


@app.get("/autores/{autor_id}/livros")
def livros_do_autor(autor_id: int, db: Session = Depends(obter_banco)):
    autor_obj = db.query(models.Autor).filter(models.Autor.id == autor_id).first()
    if autor_obj is None:
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    return {"livros": db.query(models.Livro).filter(models.Livro.autor_id == autor_id).order_by(models.Livro.titulo).all()}


# GET - Listar categorias
@app.get("/categorias")
def listar_categorias(db: Session = Depends(obter_banco)):
    categorias = db.query(models.Livro.categoria).distinct().all()

    return {
        "categorias": sorted([categoria[0] for categoria in categorias])
    }


# GET - Buscar livros pelo nome do autor
@app.get("/busca/autor/{nome}")
def buscar_por_autor(nome: str, db: Session = Depends(obter_banco)):
    livros = db.query(models.Livro).filter(
        models.Livro.autor.ilike(f"%{nome}%")
    ).all()

    return {
        "livros": livros
    }


# GET - Buscar livros por ano de publicação
@app.get("/exercicio/ano/{ano}")
def buscar_por_ano(ano: int, db: Session = Depends(obter_banco)):
    livros = db.query(models.Livro).filter(
        models.Livro.ano == ano
    ).all()

    return {
        "ano": ano,
        "livros": livros
    }


# GET - Listar livros publicados a partir de determinado ano
@app.get("/livros/depois-de/{ano}")
def livros_depois_de(ano: int, db: Session = Depends(obter_banco)):
    livros = db.query(models.Livro).filter(
        models.Livro.ano >= ano
    ).all()

    return {
        "ano": ano,
        "livros": livros
    }


# POST - Cadastrar um novo livro

# POST - Cadastrar um novo livro
@app.post("/livros", status_code=201)
def cadastrar_livro(
    novo_livro: schemas.LivroCreate,
    db: Session = Depends(obter_banco),
    autorizado: bool = Depends(verificar_admin)
):
    dados_livro = novo_livro.model_dump()

    autor_obj = db.query(models.Autor).filter(
        func.lower(models.Autor.nome) == dados_livro["autor"].lower()
    ).first()

    autor_generico_criado = False

    if autor_obj is None:
        autor_obj = models.Autor(
            nome=dados_livro["autor"],
            nacionalidade="Não informada",
            biografia=(
                f"{dados_livro['autor']} é o(a) autor(a) desta obra cadastrada "
                "na biblioteca. Esta é uma ficha genérica e deve ser editada "
                "pela administração com informações verificadas sobre o "
                "autor real."
            ),
            generico=True
        )
        db.add(autor_obj)
        db.flush()
        autor_generico_criado = True

    livro = models.Livro(**dados_livro, autor_id=autor_obj.id)

    try:
        db.add(livro)
        db.commit()
        db.refresh(livro)
    except Exception as erro:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Não foi possível cadastrar o livro."
        ) from erro

    return {
        "id": livro.id,
        "titulo": livro.titulo,
        "autor": livro.autor,
        "autor_id": livro.autor_id,
        "ano": livro.ano,
        "categoria": livro.categoria,
        "imagem_url": livro.imagem_url,
        "sinopse": livro.sinopse,
        "autor_generico_criado": autor_generico_criado
    }


# PUT - Atualizar um livro
@app.put("/livros/{id}")
def atualizar_livro(
    id: int,
    dados: schemas.LivroCreate,
    db: Session = Depends(obter_banco),
    autorizado: bool = Depends(verificar_admin)
):
    livro = db.query(models.Livro).filter(
        models.Livro.id == id
    ).first()

    if livro is None:
        raise HTTPException(
            status_code=404,
            detail="Livro não encontrado."
        )

    dados_livro = dados.model_dump()

    autor_antigo = None

    if livro.autor_id is not None:
        autor_antigo = db.query(models.Autor).filter(
            models.Autor.id == livro.autor_id
        ).first()

    autor_obj = db.query(models.Autor).filter(
        func.lower(models.Autor.nome) == dados_livro["autor"].lower()
    ).first()

    autor_generico_criado = False

    try:
        if autor_obj is None:
            autor_obj = models.Autor(
                nome=dados_livro["autor"],
                nacionalidade="Não informada",
                biografia=(
                    f"{dados_livro['autor']} é o(a) autor(a) desta obra cadastrada "
                    "na biblioteca. Esta é uma ficha genérica e deve ser editada "
                    "pela administração com informações verificadas sobre o "
                    "autor real."
                ),
                generico=True
            )
            db.add(autor_obj)
            db.flush()
            autor_generico_criado = True

        for campo, valor in dados_livro.items():
            setattr(livro, campo, valor)

        livro.autor_id = autor_obj.id

        db.flush()

        # Remover o perfil genérico antigo somente se não possuir outros livros.
        if (
            autor_antigo is not None
            and autor_antigo.generico
            and autor_antigo.id != autor_obj.id
        ):
            outros_livros = db.query(models.Livro).filter(
                models.Livro.autor_id == autor_antigo.id
            ).count()

            if outros_livros == 0:
                db.delete(autor_antigo)

        db.commit()
        db.refresh(livro)

    except Exception as erro:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Não foi possível atualizar o livro."
        ) from erro

    return {
        "id": livro.id,
        "titulo": livro.titulo,
        "autor": livro.autor,
        "autor_id": livro.autor_id,
        "ano": livro.ano,
        "categoria": livro.categoria,
        "imagem_url": livro.imagem_url,
        "sinopse": livro.sinopse,
        "autor_generico_criado": autor_generico_criado
    }


# DELETE - Excluir um livro

@app.delete("/livros/{id}")
def excluir_livro(
    id: int,
    db: Session = Depends(obter_banco),
    autorizado: bool = Depends(verificar_admin)
):
    livro = db.query(models.Livro).filter(
        models.Livro.id == id
    ).first()

    if livro is None:
        raise HTTPException(
            status_code=404,
            detail="Livro não encontrado."
        )

    # Guardar os dados antes da exclusão.
    livro_removido = {
        "id": livro.id,
        "titulo": livro.titulo,
        "autor": livro.autor,
        "autor_id": livro.autor_id,
        "ano": livro.ano,
        "categoria": livro.categoria,
        "imagem_url": livro.imagem_url,
        "sinopse": livro.sinopse
    }

    autor_obj = None

    if livro.autor_id is not None:
        autor_obj = db.query(models.Autor).filter(
            models.Autor.id == livro.autor_id
        ).first()

    autor_generico_excluido = False

    try:
        # Primeiro exclui o livro.
        db.delete(livro)
        db.flush()

        if autor_obj is not None:
            # Verifica se ainda existem livros relacionados.
            outros_livros = db.query(models.Livro).filter(
                models.Livro.autor_id == autor_obj.id
            ).count()

            # Reconhece também fichas genéricas antigas,
            # criadas antes da implementação do campo generico.
            biografia = (autor_obj.biografia or "").lower()

            ficha_generica_antiga = (
                "ficha genérica" in biografia
                or "ficha generica" in biografia
                or "autor(a) desta obra cadastrada" in biografia
            )

            eh_generico = (
                bool(autor_obj.generico)
                or ficha_generica_antiga
            )

            # Exclui o autor genérico somente se não possuir livros.
            if outros_livros == 0 and eh_generico:
                db.delete(autor_obj)
                autor_generico_excluido = True

        db.commit()

    except Exception as erro:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Não foi possível excluir o livro."
        ) from erro

    return {
        "mensagem": "Livro excluído com sucesso!",
        "livro": livro_removido,
        "autor_generico_excluido": autor_generico_excluido
    }
