from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base


class Autor(Base):
    __tablename__ = "autores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(180), nullable=False, unique=True, index=True)
    nacionalidade = Column(String(100), nullable=True)
    nascimento = Column(String(40), nullable=True)
    falecimento = Column(String(40), nullable=True)
    imagem_url = Column(String(2048), nullable=True)
    biografia = Column(Text, nullable=False, default="")
    generico = Column(Boolean, nullable=False, default=False, server_default="false")
    livros = relationship("Livro", back_populates="autor_rel", passive_deletes=True)


class Livro(Base):
    __tablename__ = "livros"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(200), nullable=False, index=True)
    autor = Column(String(180), nullable=False, index=True)  # compatibilidade com registros antigos
    autor_id = Column(Integer, ForeignKey("autores.id", ondelete="SET NULL"), nullable=True, index=True)
    ano = Column(Integer, nullable=False)
    categoria = Column(String(100), nullable=False)
    imagem_url = Column(String(2048), nullable=True)
    sinopse = Column(Text, nullable=True)
    autor_rel = relationship("Autor", back_populates="livros")
