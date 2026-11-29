import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import database
import models
import main

@pytest.fixture()
def client():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    models.Base.metadata.create_all(bind=engine)
    def override_db():
        db = TestSession()
        try: yield db
        finally: db.close()
    app = main.app
    app.dependency_overrides[main.obter_banco] = override_db
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()
    models.Base.metadata.drop_all(bind=engine)
    engine.dispose()

ADMIN = {'X-Admin-Password': 'biblioteca123'}
BOOK = {'titulo':'Livro de teste','autor':'Autora de teste','ano':2024,'categoria':'Ficção','imagem_url':None,'sinopse':'Uma sinopse suficientemente longa para apresentar o contexto, os personagens principais, o conflito central e os temas que atravessam esta obra literária.'}

def test_listar_catalogo(client):
    r=client.get('/livros'); assert r.status_code==200 and r.json()['livros']==[]

def test_crud_completo_com_senha(client):
    created=client.post('/livros',json=BOOK,headers=ADMIN); assert created.status_code==201
    item=created.json(); assert item['autor_id'] is not None
    assert client.get(f"/livros/{item['id']}").status_code==200
    updated={**BOOK,'titulo':'Livro atualizado'}
    assert client.put(f"/livros/{item['id']}",json=updated,headers=ADMIN).json()['titulo']=='Livro atualizado'
    assert client.delete(f"/livros/{item['id']}",headers=ADMIN).status_code==200
    assert client.get(f"/livros/{item['id']}").status_code==404

def test_protege_operacoes_administrativas(client):
    assert client.post('/livros',json=BOOK).status_code==401
    assert client.post('/livros',json=BOOK,headers={'X-Admin-Password':'errada'}).status_code==401

def test_validacoes_da_api(client):
    assert client.post('/livros',json={**BOOK,'titulo':'  '},headers=ADMIN).status_code==422
    assert client.post('/livros',json={**BOOK,'ano':-2},headers=ADMIN).status_code==422
    assert client.post('/livros',json={**BOOK,'sinopse':'curta'},headers=ADMIN).status_code==422
    assert client.post('/livros',json={**BOOK,'imagem_url':'capa.jpg'},headers=ADMIN).status_code==422

def test_autores_e_obras_relacionadas(client):
    created=client.post('/livros',json=BOOK,headers=ADMIN).json()
    author_id=created['autor_id']
    assert client.get('/autores').status_code==200
    assert client.get(f'/autores/{author_id}').json()['nome']=='Autora de teste'
    assert len(client.get(f'/autores/{author_id}/livros').json()['livros'])==1

def test_consulta_inexistente(client):
    assert client.get('/livros/99999').status_code==404
    assert client.get('/autores/99999').status_code==404


def test_crud_autores_protegido_e_vinculos(client):
    autor = {
        'nome': 'Autora independente',
        'nacionalidade': 'Brasileira',
        'nascimento': '1980',
        'falecimento': None,
        'imagem_url': None,
        'biografia': 'Biografia de teste com informações sobre trajetória literária e processo de criação.'
    }
    assert client.post('/autores', json=autor).status_code == 401
    criado = client.post('/autores', json=autor, headers=ADMIN)
    assert criado.status_code == 201
    autor_id = criado.json()['id']
    atualizado = {**autor, 'nome': 'Autora atualizada'}
    assert client.put(f'/autores/{autor_id}', json=atualizado, headers=ADMIN).json()['nome'] == 'Autora atualizada'
    livro = {**BOOK, 'autor': 'Autora atualizada'}
    client.post('/livros', json=livro, headers=ADMIN)
    assert client.put('/autores/99999', json=autor, headers=ADMIN).status_code == 404
    assert client.delete(f'/autores/{autor_id}').status_code == 401
    assert client.delete(f'/autores/{autor_id}', headers=ADMIN).status_code == 409
    # Não permite cadastrar outro autor com o mesmo nome.
    assert client.post('/autores', json=atualizado, headers=ADMIN).status_code == 409

    # Um autor sem livros vinculados pode ser excluído.
    independente = {**autor, 'nome': 'Autor sem obras'}
    criado_independente = client.post('/autores', json=independente, headers=ADMIN)
    assert criado_independente.status_code == 201
    independente_id = criado_independente.json()['id']
    assert client.delete(f'/autores/{independente_id}', headers=ADMIN).status_code == 200
    assert client.get(f'/autores/{independente_id}').status_code == 404
    assert client.delete('/autores/99999', headers=ADMIN).status_code == 404
