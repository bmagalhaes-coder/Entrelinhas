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
livros_iniciais = [
    {
        "titulo": "Dom Casmurro",
        "autor": "Machado de Assis",
        "ano": 1899,
        "categoria": "Literatura brasileira",
        "imagem_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQjyWLLIQ_M57b5jT4mv8_8eoCT-ZWKLjg_IK_YwjNAZa17RGFHLNjVkQRBII9QGl4KLqHFXPxu-I_t6jtziHnLPc_LuiZ2HMYgFa7PpJY&s=10",
        "sinopse": "Na velhice, Bento Santiago decide reconstruir por escrito a própria história, tentando aproximar a casa em que vive da residência de sua infância. A narrativa volta ao Rio de Janeiro do século XIX, quando Bentinho cresce sob a promessa de seguir a carreira religiosa feita por sua mãe e se apaixona pela vizinha Capitolina, a inteligente e observadora Capitu. A amizade dos dois amadurece em romance, mas o casamento e a vida adulta são atravessados pela insegurança de Bento, sobretudo depois de sua amizade com Escobar. Narrado exclusivamente pela memória interessada do protagonista, o romance transforma lembranças, silêncios e interpretações em pistas ambíguas: o leitor precisa avaliar até que ponto os acontecimentos sustentam o ciúme do narrador ou revelam sua necessidade de justificar a própria desconfiança. A obra é também um estudo da memória, da desigualdade social e dos limites de uma narrativa em primeira pessoa."
    },
    {
        "titulo": "O Pequeno Príncipe",
        "autor": "Antoine de Saint-Exupéry",
        "ano": 1943,
        "categoria": "Fantasia",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780156012195-L.jpg",
        "sinopse": "Após uma pane no avião, um piloto faz um pouso de emergência no deserto do Saara. Ali encontra um menino de outro planeta, que lhe pede o desenho de um carneiro e, aos poucos, conta a viagem que o trouxe até a Terra. O pequeno viajante deixou seu asteroide, onde cuidava de vulcões e de uma rosa de personalidade difícil, e visitou mundos habitados por adultos presos a ocupações que parecem não fazer sentido: poder, vaidade, bebida, posse e números. Na Terra, o encontro com uma raposa transforma sua compreensão dos vínculos: criar laços exige tempo, cuidado e responsabilidade. A narrativa combina aventura, humor delicado e reflexão sobre amizade, perda, afeto e a maneira como os adultos deixam de perceber o essencial. As aquarelas do próprio Saint-Exupéry fazem parte da experiência do livro e dialogam diretamente com o texto."
    },
    {
        "titulo": "1984",
        "autor": "George Orwell",
        "ano": 1949,
        "categoria": "Ficção científica",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780451524935-L.jpg",
        "sinopse": "Winston Smith trabalha no Ministério da Verdade, em uma Londres submetida ao Partido e ao olhar permanente do Grande Irmão. Sua função é alterar documentos antigos para que o passado esteja sempre de acordo com a versão oficial do governo. Embora pareça obediente, Winston conserva dúvidas e começa a registrar pensamentos proibidos, gesto perigoso em uma sociedade que vigia não apenas as ações, mas também a linguagem e a intimidade. Ao se aproximar de Julia, ele experimenta uma forma clandestina de liberdade e tenta descobrir se ainda existe resistência organizada. O romance acompanha a escalada de vigilância, propaganda, manipulação histórica e violência institucional, mostrando como o poder procura controlar até as palavras disponíveis para pensar. A obra investiga os mecanismos que tornam a verdade vulnerável quando informação, memória e linguagem ficam sob domínio político."
    },
    {
        "titulo": "A Hora da Estrela",
        "autor": "Clarice Lispector",
        "ano": 1977,
        "categoria": "Literatura brasileira",
        "imagem_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQfUbCXMFsXQuWZ0E3VqjDaJOJnSNhw0ExcbUoihH1FfPi2UCCth2chZ7WZ&s=10",
        "sinopse": "Macabéa é uma jovem alagoana que vive no Rio de Janeiro, trabalha como datilógrafa e divide um quarto com outras mulheres. Sua rotina é marcada por pouca comida, salário baixo, saúde frágil e uma dificuldade profunda de reconhecer a própria condição. Ela escuta a Rádio Relógio, coleciona informações desconexas e tenta encontrar beleza em pequenos acontecimentos, enquanto o namorado Olímpico demonstra ambições que pouco incluem a sensibilidade dela. A história é narrada por Rodrigo S. M., escritor que se questiona sobre o direito de contar a vida de alguém tão socialmente invisível. Essa mediação torna o livro também uma reflexão sobre quem tem voz, quem é representado e como a literatura pode expor a desigualdade sem transformar a personagem em simples estatística. Publicado pouco antes da morte de Clarice Lispector, o romance une experimentação formal e crítica social."
    },
    {
        "titulo": "O Hobbit",
        "autor": "J. R. R. Tolkien",
        "ano": 1937,
        "categoria": "Fantasia",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780547928227-L.jpg",
        "sinopse": "Bilbo Bolseiro leva uma vida confortável no Condado e não deseja aventuras, até receber a visita do mago Gandalf e de treze anões liderados por Thorin Escudo-de-Carvalho. O grupo pretende atravessar montanhas e florestas para recuperar o tesouro de seus antepassados, tomado pelo dragão Smaug. Bilbo é contratado como especialista em arrombamento, embora não tenha experiência alguma com jornadas perigosas. Durante o caminho, encontra trolls, goblins, elfos, aranhas gigantes e, nas profundezas das montanhas, uma criatura chamada Gollum, de quem obtém um anel misterioso. A viagem altera a imagem que Bilbo tem de si mesmo: sua inteligência, prudência e coragem passam a valer tanto quanto a força dos guerreiros. Tolkien constrói uma aventura rica em canções, mapas, genealogias e tradições de um mundo imaginário que depois seria ampliado em O Senhor dos Anéis."
    },
    {
        "titulo": "Harry Potter e a Pedra Filosofal",
        "autor": "J. K. Rowling",
        "ano": 1997,
        "categoria": "Fantasia",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780590353427-L.jpg",
        "sinopse": "Harry Potter cresce na casa dos tios, tratado como um incômodo e sem explicação para os acontecimentos estranhos que parecem acompanhá-lo. Perto de completar onze anos, começa a receber cartas insistentes e descobre, por meio de Hagrid, que é um bruxo e que seus pais morreram ao enfrentar Voldemort, um feiticeiro temido. Em Hogwarts, escola de magia e bruxaria, Harry encontra amizade em Rony Weasley e Hermione Granger, conhece professores exigentes e descobre que sua história é conhecida por todo o mundo mágico. Enquanto aprende feitiços, quadribol e regras de um universo desconhecido, percebe sinais de que alguém procura a Pedra Filosofal, objeto capaz de produzir o elixir da vida. A investigação conduz o trio a desafios que exigem memória, lógica, lealdade e coragem. O livro apresenta temas que atravessam a série: pertencimento, escolhas morais e o valor dos vínculos construídos."
    },
    {
        "titulo": "A Revolução dos Bichos",
        "autor": "George Orwell",
        "ano": 1945,
        "categoria": "Sátira política",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780451526342-L.jpg",
        "sinopse": "Cansados da exploração do proprietário humano, os animais da Granja Solar se rebelam e assumem o controle da fazenda, inspirados pelas ideias do velho Major. No início, a promessa é construir uma comunidade em que todos trabalhem e compartilhem os frutos da produção. Os porcos, considerados os mais instruídos, passam a organizar a administração, mas a disputa entre Napoleão e Bola-de-Neve transforma a revolução em luta pelo poder. Aos poucos, regras são alteradas, privilégios reaparecem e a linguagem é usada para justificar decisões que contradizem os ideais originais. Acompanhar o destino de Sansão, o cavalo trabalhador, e dos demais animais permite perceber como propaganda, medo e apagamento da memória podem converter uma promessa de igualdade em nova tirania. A fábula política de Orwell examina autoritarismo e corrupção do poder."
    },
    {
        "titulo": "Orgulho e Preconceito",
        "autor": "Jane Austen",
        "ano": 1813,
        "categoria": "Romance",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780141439518-L.jpg",
        "sinopse": "Elizabeth Bennet é uma jovem perspicaz que vive com os pais e quatro irmãs em uma sociedade na qual o casamento determina boa parte da segurança econômica das mulheres. A chegada do rico e sociável Sr. Bingley à região movimenta a vizinhança, enquanto seu amigo, o reservado Sr. Darcy, causa uma primeira impressão de arrogância. Elizabeth passa a interpretar os gestos de Darcy a partir do orgulho ferido e das informações que recebe de terceiros; ele, por sua vez, precisa confrontar os próprios preconceitos de classe. Entre bailes, visitas, propostas e escândalos familiares, a protagonista aprende que inteligência não impede julgamentos precipitados. Jane Austen combina observação social, ironia e romance para mostrar como dinheiro, reputação, educação e expectativas de gênero influenciam escolhas individuais."
    },
    {
        "titulo": "Frankenstein",
        "autor": "Mary Shelley",
        "ano": 1818,
        "categoria": "Terror",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780141439471-L.jpg",
        "sinopse": "Victor Frankenstein, estudante fascinado pelos limites da ciência, dedica-se a descobrir como produzir vida e consegue animar um ser formado a partir de partes humanas. Horrorizado com a aparência da criatura, abandona sua criação, que passa a enfrentar o mundo sem nome, orientação ou acolhimento. Ao aprender a linguagem e observar uma família à distância, o ser desenvolve consciência, sensibilidade e desejo de pertencimento; a rejeição repetida, porém, alimenta sua revolta. A narrativa é construída por relatos encaixados, começando com as cartas do explorador Robert Walton e passando pela versão de Victor e pela voz da criatura. Essa estrutura impede uma leitura simples de herói e monstro: o livro pergunta quem é responsável quando conhecimento e ambição avançam sem cuidado ético."
    },
    {
        "titulo": "O Código Da Vinci",
        "autor": "Dan Brown",
        "ano": 2003,
        "categoria": "Suspense",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780307474278-L.jpg",
        "sinopse": "Quando o curador do Museu do Louvre é encontrado morto, o simbologista Robert Langdon é chamado para interpretar uma sequência de sinais deixados na cena. A criptógrafa Sophie Neveu, ligada à vítima por laços familiares, ajuda Langdon a decifrar mensagens que apontam para obras de arte, documentos e sociedades discretas. A investigação se transforma em uma corrida por Paris e outras cidades europeias, enquanto os dois tentam entender por que uma organização está disposta a matar para impedir que determinado segredo venha à tona. Dan Brown estrutura o romance em capítulos curtos, enigmas sucessivos e mudanças rápidas de cenário, combinando suspense policial com referências a arte renascentista, arquitetura, simbologia e história religiosa. As interpretações históricas apresentadas pelos personagens fazem parte da ficção e não representam consenso acadêmico."
    },
    {
        "titulo": "A Menina que Roubava Livros",
        "autor": "Markus Zusak",
        "ano": 2005,
        "categoria": "Drama",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780375842207-L.jpg",
        "sinopse": "Na Alemanha nazista, Liesel Meminger é enviada para viver com os pais adotivos Hans e Rosa Hubermann na Rua Himmel. Durante a viagem, a morte do irmão e a separação da mãe deixam marcas que ela ainda não consegue compreender. Seu primeiro livro roubado, encontrado junto ao local do enterro, torna-se uma ligação com as palavras; Hans a ensina a ler durante a noite, no porão, e a leitura passa a oferecer abrigo em meio à propaganda e à violência. A amizade com Rudy Steiner, a presença de Max Vandenburg, um judeu escondido pela família, e os bombardeios que ameaçam o bairro ampliam o risco cotidiano. Narrada pela Morte, a história observa a capacidade das palavras de consolar, manipular e resistir. Markus Zusak acompanha a formação de Liesel sem suavizar a brutalidade histórica que cerca sua infância."
    },
    {
        "titulo": "Crime e Castigo",
        "autor": "Fiódor Dostoiévski",
        "ano": 1866,
        "categoria": "Literatura clássica",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780140449136-L.jpg",
        "sinopse": "Rodion Raskólnikov, ex-estudante que vive em um quarto miserável de São Petersburgo, formula uma teoria segundo a qual indivíduos extraordinários poderiam ultrapassar limites morais em nome de um objetivo superior. Convencido de que uma velha agiota prejudica os outros, ele decide assassiná-la, mas o crime não produz a libertação que imaginava. A culpa, a febre, o medo de ser descoberto e a necessidade de justificar o ato passam a dominar seus dias. A relação com Sônia, jovem que enfrenta a pobreza da família, oferece um contraponto de compaixão e sofrimento, enquanto o investigador Porfíri observa as contradições do suspeito. Dostoiévski transforma a investigação policial em mergulho psicológico e filosófico sobre consciência, orgulho, miséria, responsabilidade e possibilidade de redenção."
    },
    {
        "titulo": "O Grande Gatsby",
        "autor": "F. Scott Fitzgerald",
        "ano": 1925,
        "categoria": "Romance",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780743273565-L.jpg",
        "sinopse": "Nick Carraway muda-se para Long Island e passa a observar o universo de riqueza e ostentação que cerca seu vizinho Jay Gatsby, conhecido por festas grandiosas frequentadas por pessoas que mal sabem quem ele é. Gatsby construiu uma fortuna e uma imagem cuidadosamente encenada, mas seu objetivo íntimo é reencontrar Daisy Buchanan, prima de Nick e mulher por quem se apaixonou anos antes. Daisy está casada com Tom, herdeiro de uma família rica e habituado a exercer poder sobre os outros. À medida que Nick se aproxima dos personagens, percebe que o brilho da década de 1920 convive com desigualdade, racismo, irresponsabilidade e vazio moral. Fitzgerald usa a lembrança de Nick para examinar a distância entre sonho e realidade e o custo de tentar recuperar um passado idealizado."
    },
    {
        "titulo": "Drácula",
        "autor": "Bram Stoker",
        "ano": 1897,
        "categoria": "Terror",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780141439846-L.jpg",
        "sinopse": "Jonathan Harker viaja à Transilvânia para tratar de negócios imobiliários com o conde Drácula e percebe que o castelo de seu anfitrião é uma prisão disfarçada de hospitalidade. Ao mesmo tempo, acontecimentos estranhos atingem a Inglaterra: uma embarcação chega à costa sem tripulação viva, Lucy Westenra adoece de forma inexplicável e o médico Seward procura ajuda para compreender o caso. A investigação reúne cartas, diários, telegramas e recortes de jornal, fazendo com que o leitor monte o quebra-cabeça a partir de diferentes vozes. O professor Van Helsing reconhece sinais de uma ameaça sobrenatural e organiza um grupo para enfrentá-la. Bram Stoker transforma o vampiro em figura de medo ligada a desejo, contágio, poder e choque entre tradição e modernidade."
    },
    {
        "titulo": "Alice no País das Maravilhas",
        "autor": "Lewis Carroll",
        "ano": 1865,
        "categoria": "Fantasia",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780141439761-L.jpg",
        "sinopse": "Ao seguir um coelho branco apressado, Alice cai em uma toca e chega a um mundo em que tamanho, tempo, lógica e etiqueta parecem obedecer a regras próprias. Ela cresce e diminui depois de provar alimentos e bebidas, conversa com uma lagarta que questiona sua identidade, participa de um chá interminável com o Chapeleiro e encontra a autoritária Rainha de Copas. Cada encontro subverte uma convenção do mundo adulto: as palavras mudam de sentido, os argumentos são circulares e as regras são aplicadas de modo absurdo. Lewis Carroll constrói a aventura com jogos linguísticos, paradoxos e humor, explorando a curiosidade de uma criança diante de autoridades que exigem obediência sem coerência. O livro nasceu de uma história contada a Alice Liddell e foi ampliado para publicação."
    },
    {
        "titulo": "O Alquimista",
        "autor": "Paulo Coelho",
        "ano": 1988,
        "categoria": "Aventura",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780061122415-L.jpg",
        "sinopse": "Santiago, jovem pastor andaluz, tem um sonho recorrente com um tesouro próximo às pirâmides do Egito. Ao encontrar pessoas que interpretam o sonho como um chamado, decide vender parte do rebanho e atravessar o norte da África em busca do que ainda não conhece. A jornada começa com perdas e imprevistos: ele é roubado, precisa trabalhar em uma loja de cristais e aprende a observar oportunidades onde antes via apenas obstáculos. No deserto, conhece viajantes, uma mulher por quem se apaixona e um alquimista que o incentiva a escutar a própria experiência. O romance acompanha a busca material como metáfora de amadurecimento, escolhas e sentido de vida. Paulo Coelho combina narrativa de aventura, parábolas e referências espirituais para discutir desejo, coragem e responsabilidade pelo próprio caminho."
    },
    {
        "titulo": "O Sol é para Todos",
        "autor": "Harper Lee",
        "ano": 1960,
        "categoria": "Drama",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780061120084-L.jpg",
        "sinopse": "Scout Finch recorda sua infância na cidade fictícia de Maycomb, no Alabama, durante a Grande Depressão. Ao lado do irmão Jem e do amigo Dill, ela tenta compreender o vizinho Boo Radley, alvo de rumores, enquanto observa a rotina de uma comunidade marcada por hierarquias raciais. A vida da família muda quando Atticus Finch, pai de Scout e advogado, aceita defender Tom Robinson, um homem negro acusado de violentar uma mulher branca. O julgamento expõe o racismo institucional e a distância entre justiça formal e justiça real. Narrado pela perspectiva infantil de Scout, o romance contrasta a curiosidade e a empatia das crianças com os preconceitos sustentados pelos adultos. Harper Lee aborda coragem moral, formação ética, desigualdade e a dificuldade de enfrentar uma comunidade inteira quando ela protege uma injustiça."
    },
    {
        "titulo": "O Apanhador no Campo de Centeio",
        "autor": "J. D. Salinger",
        "ano": 1951,
        "categoria": "Literatura clássica",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780316769488-L.jpg",
        "sinopse": "Holden Caulfield conta, em primeira pessoa e com linguagem coloquial, os dias que se seguem à sua expulsão de uma escola preparatória. Em vez de voltar imediatamente para casa e enfrentar os pais, ele passa alguns dias circulando por Nova York, encontrando conhecidos, tentando conversar com adultos e procurando alguma relação que lhe pareça sincera. Sua crítica constante ao que chama de falsidade esconde tristeza, solidão e dificuldade de lidar com a passagem da infância para a vida adulta. A lembrança da irmã Phoebe revela um lado afetuoso que contrasta com a postura defensiva do narrador. J. D. Salinger constrói um retrato de adolescência sem transformar Holden em porta-voz infalível: suas contradições fazem parte do que torna o personagem humano."
    },
    {
        "titulo": "O Diário de Anne Frank",
        "autor": "Anne Frank",
        "ano": 1947,
        "categoria": "Biografia",
        "imagem_url": "https://covers.openlibrary.org/b/isbn/9780553296983-L.jpg",
        "sinopse": "O livro reúne os registros que Anne Frank escreveu enquanto sua família e outras pessoas judias permaneceram escondidas em um anexo secreto em Amsterdã, durante a ocupação nazista dos Países Baixos. A adolescente descreve conflitos cotidianos, medo de serem descobertos, notícias da guerra, relações entre os moradores do esconderijo e o desejo de continuar estudando e escrevendo. As entradas mostram uma jovem que observa a própria transformação, discute com os adultos, pensa sobre amizade, amor, identidade e futuro e tenta preservar uma vida interior em condições extremas. A família foi descoberta em 1944; Anne morreu em Bergen-Belsen em 1945. O diário foi publicado postumamente por seu pai, Otto Frank, único sobrevivente imediato da família. É um testemunho histórico singular, não um romance ficcional."
    },
    {
        "titulo": "O Cortiço",
        "autor": "Aluísio Azevedo",
        "ano": 1890,
        "categoria": "Literatura brasileira",
        "imagem_url": "https://m.media-amazon.com/images/I/61hI7QLrTkL.jpg",
        "sinopse": "Em um cortiço do Rio de Janeiro do século XIX, o comerciante João Romão acumula dinheiro explorando o trabalho de Bertoleza e ampliando continuamente seus negócios. Ao lado do conjunto de moradias populares está o sobrado de Miranda, cuja ascensão social desperta a ambição do vizinho. A narrativa acompanha moradores de origens diversas, suas relações amorosas, conflitos, festas, disputas e estratégias de sobrevivência, fazendo do espaço coletivo quase um personagem. Rita Baiana, Jerônimo, Pombinha e outros habitantes revelam como ambiente, condições materiais e preconceitos moldam comportamentos no olhar naturalista de Aluísio Azevedo. O romance examina exploração econômica, racismo, desejo e mobilidade social, retratando a cidade como organismo em transformação."
    },
    {
        "titulo": "Memórias Póstumas de Brás Cubas",
        "autor": "Machado de Assis",
        "ano": 1881,
        "categoria": "Literatura brasileira",
        "imagem_url": None,
        "sinopse": "A narrativa acompanha Brás Cubas depois da morte: do além, ele decide contar sua vida sem a obrigação de parecer virtuoso. Em capítulos curtos, relembra a infância, os amores, a ambição política e os projetos que não deram certo, enquanto conversa ironicamente com o leitor. A forma fragmentada permite que Machado questione as convenções do romance e exponha a vaidade das elites do século XIX. O narrador tenta controlar a própria imagem, mas suas digressões revelam egoísmo, contradições e limites morais. A obra é um marco do Realismo brasileiro pela experimentação formal, pelo humor ácido e pela crítica social."
    },
    {
        "titulo": "Quincas Borba",
        "autor": "Machado de Assis",
        "ano": 1891,
        "categoria": "Literatura brasileira",
        "imagem_url": None,
        "sinopse": "Rubião herda a fortuna do filósofo Quincas Borba e deixa a cidade de Barbacena para viver no Rio de Janeiro. A mudança o aproxima do casal Cristiano Palha e Sofia, cuja gentileza esconde interesses financeiros e afetivos. Aos poucos, Rubião confunde amizade, paixão e prestígio, enquanto a filosofia do Humanitismo, criada por Quincas, funciona como sátira das justificativas usadas para legitimar a competição social. Machado constrói uma narrativa sobre ingenuidade, manipulação e desejo de ascensão, acompanhando a deterioração emocional do protagonista sem reduzir os demais personagens a figuras simples."
    },
    {
        "titulo": "Voo Noturno",
        "autor": "Antoine de Saint-Exupéry",
        "ano": 1931,
        "categoria": "Literatura francesa",
        "imagem_url": None,
        "sinopse": "Em uma companhia de correio aéreo na América do Sul, pilotos enfrentam tempestades e longas distâncias para manter as rotas noturnas em funcionamento. O diretor Rivière acredita que a regularidade do serviço depende de disciplina e coragem, mas precisa lidar com o risco real de perder seus funcionários. A trajetória do piloto Fabien, isolado em meio a uma tempestade, cruza-se com a espera angustiada de quem acompanha as notícias em terra. Saint-Exupéry transforma sua experiência na aviação postal em uma reflexão sobre dever, solidariedade, liderança e o preço humano do progresso técnico."
    },
    {
        "titulo": "Homenagem à Catalunha",
        "autor": "George Orwell",
        "ano": 1938,
        "categoria": "Memórias e reportagem",
        "imagem_url": None,
        "sinopse": "Neste relato autobiográfico, Orwell descreve sua experiência na Guerra Civil Espanhola, para a qual viajou como voluntário ao lado das forças republicanas. O autor narra a vida nas trincheiras, a camaradagem entre combatentes, a escassez de recursos e as disputas políticas que fragmentavam o campo antifascista. Depois de ser ferido, também acompanha a repressão contra grupos de esquerda em Barcelona. A obra combina observação direta e reflexão política, mostrando como propaganda, censura e rivalidades ideológicas podem distorcer a compreensão de um conflito. É um testemunho importante para entender a formação do pensamento político de Orwell."
    },
    {
        "titulo": "Laços de Família",
        "autor": "Clarice Lispector",
        "ano": 1960,
        "categoria": "Contos brasileiros",
        "imagem_url": None,
        "sinopse": "A coletânea reúne contos em que acontecimentos cotidianos provocam rupturas na percepção de personagens comuns. Uma mulher observa um cego mascando chiclete e sente sua rotina desestabilizada; outras personagens enfrentam tensões familiares, desejos reprimidos e instantes de revelação diante de situações aparentemente banais. Clarice investiga a vida interior com linguagem precisa, atenção aos gestos e mudanças súbitas de consciência. Em vez de depender de grandes aventuras, os textos revelam conflitos escondidos nas relações domésticas e sociais. O livro é uma das referências centrais da contística brasileira do século XX."
    },
    {
        "titulo": "A Sociedade do Anel",
        "autor": "J. R. R. Tolkien",
        "ano": 1954,
        "categoria": "Fantasia épica",
        "imagem_url": None,
        "sinopse": "Frodo Bolseiro recebe de Bilbo um anel que parece comum, mas logo descobre que ele é o Um Anel, instrumento de poder criado por Sauron. Para impedir que o objeto retorne ao seu criador, Frodo deixa o Condado acompanhado por amigos e passa a integrar uma jornada que reúne povos e tradições da Terra-média. A Sociedade formada em Valfenda enfrenta perseguições, dilemas e perdas enquanto tenta atravessar territórios perigosos. Tolkien combina mitologia inventada, línguas, mapas e histórias antigas para explorar amizade, coragem, tentação e responsabilidade diante de um poder que corrompe."
    },
    {
        "titulo": "Harry Potter e a Câmara Secreta",
        "autor": "J. K. Rowling",
        "ano": 1998,
        "categoria": "Fantasia",
        "imagem_url": None,
        "sinopse": "No segundo ano em Hogwarts, Harry retorna à escola apesar dos avisos de Dobby, um elfo doméstico que tenta afastá-lo de um perigo misterioso. Alunos começam a ser encontrados petrificados e mensagens anunciam a reabertura da Câmara Secreta, ligada a uma antiga lenda sobre a origem da escola. Com Rony e Hermione, Harry investiga pistas em diários, corredores e lembranças do passado de Hogwarts. A aventura amplia o universo mágico e aborda preconceito contra nascidos trouxas, memória, identidade e a diferença entre herança familiar e escolhas individuais."
    },
    {
        "titulo": "Emma",
        "autor": "Jane Austen",
        "ano": 1815,
        "categoria": "Romance",
        "imagem_url": None,
        "sinopse": "Emma Woodhouse é inteligente, rica e convencida de que possui talento para organizar a vida amorosa das pessoas ao seu redor. Ao tentar aproximar sua amiga Harriet de pretendentes que considera adequados, interpreta sinais de maneira equivocada e provoca constrangimentos. A convivência com o reservado Sr. Knightley a leva a reconhecer os próprios limites e a perceber sentimentos que não havia considerado. Jane Austen combina humor, diálogos e observação social para examinar classe, casamento, vaidade e amadurecimento, construindo uma protagonista cuja autoconfiança precisa ser confrontada pela experiência."
    },
    {
        "titulo": "O Último Homem",
        "autor": "Mary Shelley",
        "ano": 1826,
        "categoria": "Ficção científica",
        "imagem_url": None,
        "sinopse": "Ambientado no fim do século XXI imaginado pela autora, o romance acompanha Lionel Verney e seus amigos enquanto uma epidemia devastadora se espalha pelo mundo. A narrativa começa com esperanças políticas e projetos de transformação social, mas a doença desorganiza instituições, separa famílias e reduz progressivamente a população. Mary Shelley utiliza a ficção de catástrofe para refletir sobre amizade, luto, fragilidade das civilizações e limites da ambição humana. A obra também é marcada por elementos autobiográficos e pela memória de pessoas próximas à escritora, transformando o futuro imaginado em meditação sobre perda e sobrevivência."
    },
    {
        "titulo": "Anjos e Demônios",
        "autor": "Dan Brown",
        "ano": 2000,
        "categoria": "Suspense",
        "imagem_url": None,
        "sinopse": "O simbologista Robert Langdon é chamado ao CERN após a morte de um cientista e o roubo de uma substância experimental extremamente perigosa. As pistas apontam para uma sociedade secreta histórica e para uma ameaça contra o Vaticano durante a eleição de um novo papa. Ao lado da cientista Vittoria Vetra, Langdon percorre igrejas, monumentos e arquivos de Roma, tentando decifrar símbolos antes que o prazo termine. Dan Brown organiza o romance como uma corrida contra o tempo, combinando enigmas, arte, arquitetura e conspiração em uma trama de ritmo acelerado. Os elementos históricos são utilizados como matéria de ficção."
    },
    {
        "titulo": "Eu Sou o Mensageiro",
        "autor": "Markus Zusak",
        "ano": 2002,
        "categoria": "Drama",
        "imagem_url": None,
        "sinopse": "Ed Kennedy é um jovem motorista de táxi cuja vida parece limitada à rotina, às partidas de cartas e à convivência com o cachorro Doorman. Depois de impedir um assalto por acaso, começa a receber cartas de baralho com endereços e nomes, acompanhadas de mensagens que o levam a intervir na vida de desconhecidos. Cada tarefa exige que Ed observe situações de solidão, violência ou abandono e decida como pode ajudar. Markus Zusak constrói uma narrativa sobre responsabilidade e transformação pessoal, perguntando se pequenos gestos podem alterar a maneira como alguém compreende a própria existência."
    },
    {
        "titulo": "O Idiota",
        "autor": "Fiódor Dostoiévski",
        "ano": 1869,
        "categoria": "Literatura russa",
        "imagem_url": None,
        "sinopse": "O príncipe Míchkin retorna à Rússia depois de passar anos em tratamento na Suíça. Sua sinceridade, compaixão e falta de malícia contrastam com os jogos de interesse da sociedade de São Petersburgo. Ao se aproximar de Nastássia Filíppovna e Aglaia, torna-se parte de relações marcadas por orgulho, dinheiro, ciúme e sofrimento. Dostoiévski investiga o que acontece quando uma pessoa profundamente generosa entra em um ambiente que interpreta a bondade como fraqueza ou ingenuidade. O romance articula dilemas morais e psicológicos, sem oferecer respostas fáceis sobre inocência e responsabilidade."
    },
    {
        "titulo": "Suave é a Noite",
        "autor": "F. Scott Fitzgerald",
        "ano": 1934,
        "categoria": "Romance",
        "imagem_url": None,
        "sinopse": "Dick Diver é um psiquiatra promissor que vive na Riviera Francesa com Nicole, sua esposa e antiga paciente, em meio a um círculo de expatriados ricos. A chegada da jovem atriz Rosemary Hoyt altera o equilíbrio do grupo e expõe tensões que já existiam no casamento. A narrativa acompanha a ascensão e a queda de Dick, observando como ambição, dependência emocional, dinheiro e expectativas sociais podem comprometer uma identidade construída com cuidado. Fitzgerald combina observação psicológica e crítica ao privilégio para retratar o brilho frágil da vida de luxo entre as guerras."
    },
    {
        "titulo": "A Joia das Sete Estrelas",
        "autor": "Bram Stoker",
        "ano": 1903,
        "categoria": "Terror gótico",
        "imagem_url": None,
        "sinopse": "O advogado Malcolm Ross é chamado à casa do egiptólogo Abel Trelawny depois que o pesquisador é encontrado em estado misterioso, cercado por objetos ligados a uma antiga tumba. A filha de Trelawny, Margaret, participa da investigação que tenta compreender os rituais e a história de uma poderosa rainha egípcia. À medida que os personagens estudam inscrições, amuletos e relatos arqueológicos, a fronteira entre pesquisa científica e ameaça sobrenatural se torna incerta. Bram Stoker utiliza o fascínio vitoriano pelo Egito antigo para construir uma história de suspense sobre conhecimento, ambição e forças que talvez não devam ser despertadas."
    },
    {
        "titulo": "Através do Espelho e o que Alice Encontrou por Lá",
        "autor": "Lewis Carroll",
        "ano": 1871,
        "categoria": "Fantasia",
        "imagem_url": None,
        "sinopse": "Alice atravessa o espelho da sala e chega a um mundo organizado como um grande tabuleiro de xadrez, no qual precisa avançar casas até se tornar rainha. Nesse lugar, a lógica cotidiana é invertida: personagens discutem o sentido das palavras, o tempo parece agir de maneira própria e acontecimentos absurdos são tratados como naturais. Carroll explora jogos linguísticos, paradoxos e humor para questionar convenções e autoridade. A continuação amplia o universo de Alice e transforma a curiosidade da protagonista em uma aventura sobre identidade, linguagem e as regras que organizam a realidade."
    },
    {
        "titulo": "Brida",
        "autor": "Paulo Coelho",
        "ano": 1990,
        "categoria": "Romance espiritual",
        "imagem_url": None,
        "sinopse": "Brida é uma jovem irlandesa interessada em compreender sua ligação com o mundo espiritual e em descobrir o próprio caminho. Ao procurar pessoas que possam orientá-la, conhece um mago e uma mulher que ensina tradições ligadas à natureza e à intuição. O aprendizado exige escolhas, confiança e confronto com dúvidas pessoais, enquanto a protagonista tenta conciliar conhecimento, afeto e autonomia. Paulo Coelho constrói uma narrativa de formação que utiliza elementos esotéricos e simbólicos para discutir busca interior, liberdade e a maneira como diferentes experiências podem transformar a percepção de si."
    },
    {
        "titulo": "Vá, Coloque um Vigia",
        "autor": "Harper Lee",
        "ano": 2015,
        "categoria": "Romance",
        "imagem_url": None,
        "sinopse": "Jean Louise Finch, conhecida como Scout, retorna adulta à cidade de Maycomb para visitar a família. A viagem, que parecia uma reunião tranquila, torna-se um confronto com lembranças da infância e com mudanças nas posições políticas e morais das pessoas que ela admirava. Ao descobrir atitudes de seu pai e de outros moradores que entram em choque com suas convicções, precisa rever a imagem idealizada que construiu sobre a comunidade. O romance aborda amadurecimento, consciência individual, racismo e desilusão. Foi publicado décadas depois de O Sol é para Todos e apresenta personagens em outro momento de suas vidas."
    },
    {
        "titulo": "Franny e Zooey",
        "autor": "J. D. Salinger",
        "ano": 1961,
        "categoria": "Ficção norte-americana",
        "imagem_url": None,
        "sinopse": "Franny Glass, universitária, retorna para visitar a família depois de uma crise emocional provocada por sua insatisfação com a superficialidade que percebe no ambiente acadêmico. Seu irmão Zooey tenta compreender o que está acontecendo e conversa com ela sobre espiritualidade, vaidade e a dificuldade de agir com sinceridade. A obra reúne uma novela e uma narrativa centrada nos irmãos Glass, personagens recorrentes na ficção de Salinger. Com diálogos extensos e humor, o autor examina a busca por sentido e o conflito entre idealismo e vida cotidiana."
    },
    {
        "titulo": "Contos do esconderijo e outras histórias",
        "autor": "Anne Frank",
        "ano": 1949,
        "categoria": "Contos e escritos",
        "imagem_url": None,
        "sinopse": "Além do diário que a tornou conhecida, Anne Frank escreveu contos, lembranças, ensaios curtos e esboços de histórias. Esta coletânea reúne textos que permitem observar seu interesse pela escrita, sua imaginação e o modo como registrava pessoas e acontecimentos ao redor. Alguns relatos foram iniciados antes do período no esconderijo; outros refletem a rotina, os conflitos e as esperanças da adolescente durante a ocupação nazista. A leitura complementa o diário ao apresentar Anne como uma jovem escritora em formação, com projetos literários próprios, e não apenas como símbolo histórico."
    },
    {
        "titulo": "Casa de Pensão",
        "autor": "Aluísio Azevedo",
        "ano": 1884,
        "categoria": "Literatura brasileira",
        "imagem_url": None,
        "sinopse": "Amâncio, jovem maranhense que chega ao Rio de Janeiro para estudar medicina, instala-se em uma casa de pensão e passa a conviver com moradores de interesses variados. Sua formação, marcada por uma educação permissiva e por conflitos familiares, influencia as decisões que toma diante de relações amorosas e pressões sociais. A narrativa acompanha intrigas, ambição e disputas em um ambiente urbano onde reputação e dinheiro pesam sobre as escolhas. Aluísio Azevedo utiliza procedimentos naturalistas para observar a influência do meio e das condições sociais sobre os indivíduos, sem deixar de construir uma trama de tensão e crítica."
    }
]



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
    duplicado = db.query(models.Autor).filter(func.lower(models.Autor.nome) == dados.nome.lower(), models.Autor.id != autor_id).first()
    if duplicado:
        raise HTTPException(status_code=409, detail="Já existe outro autor com esse nome.")
    nome_antigo = autor.nome
    for campo, valor in dados.model_dump().items():
        setattr(autor, campo, valor)
    if nome_antigo != autor.nome:
        db.query(models.Livro).filter(models.Livro.autor_id == autor_id).update({models.Livro.autor: autor.nome}, synchronize_session=False)
    db.commit()
    db.refresh(autor)
    return {"id": autor.id, "nome": autor.nome, "nacionalidade": autor.nacionalidade, "nascimento": autor.nascimento, "falecimento": autor.falecimento, "imagem_url": autor.imagem_url, "biografia": autor.biografia, "quantidade_livros": len(autor.livros)}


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
@app.post("/livros", status_code=201)
def cadastrar_livro(
    novo_livro: schemas.LivroCreate,
    db: Session = Depends(obter_banco),
    autorizado: bool = Depends(verificar_admin)
):
    dados_livro = novo_livro.model_dump()
    autor_obj = db.query(models.Autor).filter(func.lower(models.Autor.nome) == dados_livro["autor"].lower()).first()
    if autor_obj is None:
        autor_obj = models.Autor(nome=dados_livro["autor"], nacionalidade="Não informada", biografia=f"{dados_livro['autor']} é o(a) autor(a) desta obra cadastrada na biblioteca. A ficha biográfica poderá ser complementada pela administração com informações verificadas sobre sua trajetória, contexto literário e processo de criação.")
        db.add(autor_obj)
        db.flush()
    livro = models.Livro(**dados_livro, autor_id=autor_obj.id)

    try:
        db.add(livro)
        db.commit()
        db.refresh(livro)
    except Exception as erro:
        db.rollback()
        raise HTTPException(status_code=500, detail="Não foi possível cadastrar o livro.") from erro
    return livro


# PUT - Atualizar um livro existente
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
            detail="Livro não encontrado"
        )

    dados_atualizados = dados.model_dump()
    autor_obj = db.query(models.Autor).filter(func.lower(models.Autor.nome) == dados_atualizados["autor"].lower()).first()
    if autor_obj is None:
        autor_obj = models.Autor(nome=dados_atualizados["autor"], nacionalidade="Não informada", biografia=f"{dados_atualizados['autor']} é o(a) autor(a) desta obra cadastrada na biblioteca. A ficha biográfica poderá ser complementada pela administração com informações verificadas sobre sua trajetória, contexto literário e processo de criação.")
        db.add(autor_obj)
        db.flush()
    for campo, valor in dados_atualizados.items():
        setattr(livro, campo, valor)
    livro.autor_id = autor_obj.id

    try:
        db.commit()
        db.refresh(livro)
    except Exception as erro:
        db.rollback()
        raise HTTPException(status_code=500, detail="Não foi possível atualizar o livro.") from erro
    return livro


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
            detail="Livro não encontrado"
        )

    livro_removido = {
        "id": livro.id,
        "titulo": livro.titulo,
        "autor": livro.autor,
        "ano": livro.ano,
        "categoria": livro.categoria,
        "imagem_url": livro.imagem_url,
        "sinopse": livro.sinopse
    }

    try:
        db.delete(livro)
        db.commit()
    except Exception as erro:
        db.rollback()
        raise HTTPException(status_code=500, detail="Não foi possível excluir o livro.") from erro

    return {
        "mensagem": "Livro excluído com sucesso!",
        "livro": livro_removido
    }