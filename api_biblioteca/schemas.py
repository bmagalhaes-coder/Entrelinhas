from pydantic import BaseModel, ConfigDict, Field, field_validator


class LivroBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=200)
    autor: str = Field(..., min_length=1, max_length=180)
    ano: int = Field(..., ge=1, le=2100)
    categoria: str = Field(..., min_length=1, max_length=100)
    imagem_url: str | None = Field(default=None, max_length=2048)
    sinopse: str | None = Field(default=None, min_length=100, max_length=10000)

    @field_validator("titulo", "autor", "categoria")
    @classmethod
    def texto_obrigatorio(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("Este campo não pode ficar vazio.")
        return valor

    @field_validator("imagem_url")
    @classmethod
    def url_imagem(cls, valor: str | None) -> str | None:
        if valor is None or not valor.strip():
            return None
        valor = valor.strip()
        if not valor.lower().startswith(("https://", "http://")):
            raise ValueError("A imagem deve usar um endereço HTTP ou HTTPS.")
        return valor


class LivroCreate(LivroBase):
    pass


class LivroResponse(LivroBase):
    id: int
    autor_id: int | None = None
    model_config = ConfigDict(from_attributes=True)


class AutorResponse(BaseModel):
    id: int
    nome: str
    nacionalidade: str | None = None
    nascimento: str | None = None
    falecimento: str | None = None
    imagem_url: str | None = None
    biografia: str
    quantidade_livros: int = 0
    model_config = ConfigDict(from_attributes=True)


class AutorCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=180)
    nacionalidade: str | None = Field(None, max_length=100)
    nascimento: str | None = Field(None, max_length=40)
    falecimento: str | None = Field(None, max_length=40)
    imagem_url: str | None = Field(None, max_length=2048)
    biografia: str = Field(..., min_length=40, max_length=12000)

    @field_validator("nome", "biografia")
    @classmethod
    def sem_vazio(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("O campo não pode ficar vazio.")
        return valor
