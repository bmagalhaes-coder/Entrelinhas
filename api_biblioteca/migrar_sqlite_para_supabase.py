"""Copia os dados do biblioteca.db local para um Supabase PostgreSQL vazio.

Execute uma única vez, antes de iniciar a API pela primeira vez com o Supabase.
O script não apaga nem altera o arquivo SQLite de origem.
"""
import sqlite3
from pathlib import Path
from sqlalchemy import text

import database
import models

ORIGEM = Path(__file__).resolve().parent / "biblioteca.db"


def main():
    if not ORIGEM.exists():
        raise SystemExit(f"Arquivo SQLite não encontrado: {ORIGEM}")
    if database.engine.dialect.name != "postgresql":
        raise SystemExit("SUPABASE_DATABASE_URL não aponta para PostgreSQL. Confira o arquivo .env.")

    origem = sqlite3.connect(ORIGEM)
    origem.row_factory = sqlite3.Row
    try:
        autores = [dict(r) for r in origem.execute("SELECT * FROM autores").fetchall()] if "autores" in {x[0] for x in origem.execute("SELECT name FROM sqlite_master WHERE type='table'")} else []
        livros = [dict(r) for r in origem.execute("SELECT * FROM livros").fetchall()]
    finally:
        origem.close()

    models.Base.metadata.create_all(bind=database.engine)
    with database.engine.begin() as destino:
        total = destino.execute(text("SELECT (SELECT COUNT(*) FROM autores) + (SELECT COUNT(*) FROM livros)")).scalar_one()
        if total:
            raise SystemExit(
                "O banco Supabase já contém registros. Para evitar duplicações ou sobrescrita, "
                "a migração só é executada em um banco vazio. Faça backup antes de decidir como prosseguir."
            )

        colunas_autor = {c.name for c in models.Autor.__table__.columns}
        for registro in autores:
            dados = {k: v for k, v in registro.items() if k in colunas_autor}
            destino.execute(models.Autor.__table__.insert().values(**dados))

        colunas_livro = {c.name for c in models.Livro.__table__.columns}
        for registro in livros:
            dados = {k: v for k, v in registro.items() if k in colunas_livro}
            destino.execute(models.Livro.__table__.insert().values(**dados))

        # Ajusta os contadores de IDs após inserir os IDs originais do SQLite.
        for tabela in ("autores", "livros"):
            destino.execute(text(
                f"SELECT setval(pg_get_serial_sequence('{tabela}', 'id'), "
                f"COALESCE((SELECT MAX(id) FROM {tabela}), 1), "
                f"EXISTS(SELECT 1 FROM {tabela}))"
            ))

    print(f"Migração concluída: {len(autores)} autores e {len(livros)} livros copiados.")
    print("O arquivo SQLite original foi mantido intacto.")


if __name__ == "__main__":
    main()
