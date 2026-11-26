from mongo_cursos.conexao import obter_banco
from pymongo.errors import WriteError


def configurar_colecoes(banco):
    """
    Cria as coleções necessárias e configura
    as regras de validação e os índices.
    """

    nomes_colecoes = banco.list_collection_names()

    # Validação da coleção cursos
    validacao_cursos = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "titulo",
                "categoria",
                "preco",
                "vagas",
                "modulos"
            ],
            "properties": {
                "titulo": {
                    "bsonType": "string",
                    "description": "O título do curso é obrigatório."
                },
                "categoria": {
                    "bsonType": "string",
                    "description": "A categoria do curso é obrigatória."
                },
                "preco": {
                    "bsonType": ["int", "double", "decimal"],
                    "minimum": 0,
                    "description": "O preço não pode ser negativo."
                },
                "vagas": {
                    "bsonType": "int",
                    "minimum": 0,
                    "description": "O número de vagas não pode ser negativo."
                },
                "modulos": {
                    "bsonType": "array",
                    "description": "Os módulos devem ser armazenados em uma lista."
                }
            }
        }
    }

    # Cria ou atualiza a coleção cursos
    if "cursos" not in nomes_colecoes:
        banco.create_collection(
            "cursos",
            validator=validacao_cursos,
            validationLevel="strict",
            validationAction="error"
        )
        print("Coleção cursos criada com validação.")

    else:
        banco.command({
            "collMod": "cursos",
            "validator": validacao_cursos,
            "validationLevel": "strict",
            "validationAction": "error"
        })
        print("Validação da coleção cursos atualizada.")

    # Cria as demais coleções, caso ainda não existam
    for nome in ["alunos", "matriculas"]:
        if nome not in nomes_colecoes:
            banco.create_collection(nome)
            print(f"Coleção {nome} criada.")
        else:
            print(f"Coleção {nome} já existe.")

    # Impede que dois alunos tenham o mesmo e-mail
    banco.alunos.create_index(
        "email",
        unique=True
    )

    # Impede que um aluno se matricule duas vezes no mesmo curso
    banco.matriculas.create_index(
        [("aluno_id", 1), ("curso_id", 1)],
        unique=True
    )

    print("Índices criados com sucesso.")


def demonstrar_validacao(banco):
    """
    Tenta inserir um curso com preço negativo
    para demonstrar que a validação funciona.
    """

    curso_invalido = {
        "titulo": "Curso de Teste",
        "categoria": "Teste",
        "carga_horaria": 10,
        "preco": -50.00,
        "vagas": 10,
        "tags": ["teste"],
        "instrutor": {
            "nome": "Instrutor Teste",
            "email": "teste@aprendamais.com"
        },
        "modulos": []
    }

    try:
        banco.cursos.insert_one(curso_invalido)

        print("ERRO: o banco aceitou um preço negativo!")

    except WriteError:
        print("Validação funcionando!")
        print("O MongoDB rejeitou o curso com preço negativo.")


def main():
    try:
        banco = obter_banco()

        configurar_colecoes(banco)

        demonstrar_validacao(banco)

        print("\nModelagem do banco concluída!")

    except Exception as erro:
        print("Erro ao configurar o banco:", erro)


if __name__ == "__main__":
    main()