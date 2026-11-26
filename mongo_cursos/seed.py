
import random
from datetime import datetime, timedelta, timezone
from faker import Faker

from mongo_cursos.conexao import obter_banco
from mongo_cursos.modelagem import configurar_colecoes


# Quantidade inicial de vagas por curso
VAGAS_INICIAIS = 30


# Geradores aleatórios com resultados reproduzíveis
gerador = random.Random(42)

fake = Faker("pt_BR")
fake.seed_instance(42)


def gerar_cursos():
    """Gera 30 cursos distribuídos em 5 categorias."""

    categorias = [
        "Programação",
        "Dados",
        "Design",
        "Marketing",
        "Negócios"
    ]

    cursos = []

    titulos = {
        "Programação": [
            "Python do Zero",
            "Java para Iniciantes",
            "Desenvolvimento Web",
            "JavaScript Moderno",
            "Lógica de Programação",
            "Programação Orientada a Objetos"
        ],
        "Dados": [
            "Python para Análise de Dados",
            "Introdução ao SQL",
            "Excel para Análise de Dados",
            "Power BI na Prática",
            "Estatística para Dados",
            "Visualização de Dados"
        ],
        "Design": [
            "Design Gráfico Básico",
            "UX Design",
            "UI Design",
            "Figma para Iniciantes",
            "Teoria das Cores",
            "Design de Interfaces"
        ],
        "Marketing": [
            "Marketing Digital",
            "Gestão de Redes Sociais",
            "SEO na Prática",
            "Marketing de Conteúdo",
            "Tráfego Pago",
            "Copywriting"
        ],
        "Negócios": [
            "Empreendedorismo",
            "Gestão de Projetos",
            "Educação Financeira",
            "Liderança e Gestão",
            "Planejamento Estratégico",
            "Gestão de Pequenos Negócios"
        ]
    }

    instrutores = [
        {"nome": "Ana Lima", "email": "ana@aprendamais.com"},
        {"nome": "Carlos Souza", "email": "carlos@aprendamais.com"},
        {"nome": "Mariana Costa", "email": "mariana@aprendamais.com"},
        {"nome": "Pedro Alves", "email": "pedro@aprendamais.com"},
        {"nome": "Juliana Rocha", "email": "juliana@aprendamais.com"}
    ]

    for indice, categoria in enumerate(categorias):
        for numero, titulo in enumerate(titulos[categoria], start=1):

            curso_numero = indice * 6 + numero

            cursos.append({
                "_id": f"curso_{curso_numero:02d}",
                "titulo": titulo,
                "categoria": categoria,
                "carga_horaria": gerador.choice([10, 20, 30, 40, 60]),
                "preco": round(gerador.uniform(49.90, 399.90), 2),
                "vagas": VAGAS_INICIAIS,
                "tags": [
                    categoria.lower(),
                    titulo.split()[0].lower(),
                    "iniciante"
                ],
                "instrutor": gerador.choice(instrutores),
                "modulos": [
                    {
                        "ordem": 1,
                        "titulo": "Introdução",
                        "aulas": ["Apresentação", "Conceitos básicos"]
                    },
                    {
                        "ordem": 2,
                        "titulo": "Conteúdo principal",
                        "aulas": ["Fundamentos", "Aplicação prática"]
                    },
                    {
                        "ordem": 3,
                        "titulo": "Projeto final",
                        "aulas": ["Desenvolvimento", "Conclusão"]
                    }
                ]
            })

    return cursos


def gerar_alunos():
    """Gera 10 alunos fictícios utilizando Faker."""

    alunos = []

    for indice in range(1, 11):
        alunos.append({
            "_id": f"aluno_{indice:02d}",
            "nome": fake.name(),
            "email": fake.unique.email(),
            "data_cadastro": (
                datetime.now(timezone.utc) - timedelta(days=indice * 10)
            )
        })

    return alunos


def gerar_matriculas(alunos, cursos):
    """Gera 30 matrículas sem repetir aluno e curso."""

    matriculas = []
    numero = 1

    for aluno in alunos:
        cursos_escolhidos = gerador.sample(cursos, 3)

        for curso in cursos_escolhidos:
            progresso = gerador.choice([0, 25, 50, 75, 100])

            matricula = {
                "_id": f"matricula_{numero:02d}",
                "aluno_id": aluno["_id"],
                "curso_id": curso["_id"],
                "data_matricula": datetime.now(timezone.utc),
                "progresso": progresso,
                "concluida": progresso == 100
            }

            if progresso == 100:
                matricula["nota"] = gerador.randint(1, 5)

            matriculas.append(matricula)
            numero += 1

    return matriculas


def inserir_sem_duplicar(colecao, documentos):
    """
    Insere somente documentos que ainda não existem.
    Utiliza o campo _id para identificar registros.
    """

    ids_existentes = set(colecao.distinct("_id"))

    novos_documentos = [
        documento
        for documento in documentos
        if documento["_id"] not in ids_existentes
    ]

    if novos_documentos:
        resultado = colecao.insert_many(novos_documentos)

        print(
            f"{len(resultado.inserted_ids)} documento(s) "
            f"inserido(s) em {colecao.name}."
        )
    else:
        print(f"Nenhum documento novo para inserir em {colecao.name}.")


def recalcular_vagas(banco):
    """
    Recalcula as vagas disponíveis considerando
    todas as matrículas existentes no banco.
    """

    for curso in banco.cursos.find({}, {"_id": 1}):

        quantidade_matriculas = banco.matriculas.count_documents({
            "curso_id": curso["_id"]
        })

        vagas_disponiveis = max(
            0,
            VAGAS_INICIAIS - quantidade_matriculas
        )

        banco.cursos.update_one(
            {"_id": curso["_id"]},
            {"$set": {"vagas": vagas_disponiveis}}
        )

    print("Vagas dos cursos recalculadas com sucesso.")


def executar_seed():
    """Executa a carga inicial do banco de dados."""

    banco = obter_banco()

    # Garante que as coleções e os índices existam
    configurar_colecoes(banco)

    cursos = gerar_cursos()
    alunos = gerar_alunos()
    matriculas = gerar_matriculas(alunos, cursos)

    print("\nIniciando carga inicial...\n")

    inserir_sem_duplicar(banco.cursos, cursos)
    inserir_sem_duplicar(banco.alunos, alunos)
    inserir_sem_duplicar(banco.matriculas, matriculas)

    # Recalcula as vagas com base nas matrículas realmente salvas
    recalcular_vagas(banco)

    print("\nQuantidade de documentos no banco:")

    print(f"Cursos: {banco.cursos.count_documents({})}")
    print(f"Alunos: {banco.alunos.count_documents({})}")
    print(f"Matrículas: {banco.matriculas.count_documents({})}")

    print("\nCarga inicial concluída!")


if __name__ == "__main__":
    try:
        executar_seed()

    except Exception as erro:
        print("Erro ao executar a carga inicial:", erro)
