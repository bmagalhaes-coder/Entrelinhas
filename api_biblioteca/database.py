import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv("BIBLIOTECA_DATABASE_URL", f"sqlite:///{(BASE_DIR / 'biblioteca.db').as_posix()}")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def atualizar_banco():
    if not DATABASE_URL.startswith("sqlite"):
        return
    with engine.begin() as conn:
        tabelas = {r[0] for r in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()}
        if "livros" in tabelas:
            colunas = {r[1] for r in conn.execute(text("PRAGMA table_info(livros)")).fetchall()}
            if "imagem_url" not in colunas:
                conn.execute(text("ALTER TABLE livros ADD COLUMN imagem_url VARCHAR"))
            if "sinopse" not in colunas:
                conn.execute(text("ALTER TABLE livros ADD COLUMN sinopse TEXT"))
            if "autor_id" not in colunas:
                conn.execute(text("ALTER TABLE livros ADD COLUMN autor_id INTEGER REFERENCES autores(id) ON DELETE SET NULL"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


atualizar_banco()
