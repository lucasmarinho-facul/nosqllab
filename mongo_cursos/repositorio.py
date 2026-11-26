
from datetime import datetime, timezone
from uuid import uuid4

from mongo_cursos.conexao import obter_banco


def buscar_cursos(categoria=None, preco_max=None, tag=None):
    """
    Busca cursos utilizando filtros opcionais.
    Não retorna a lista de módulos.
    """

    banco = obter_banco()

    filtros = {}

    if categoria is not None:
        filtros["categoria"] = categoria

    if preco_max is not None:
        filtros["preco"] = {"$lte": preco_max}

    if tag is not None:
        filtros["tags"] = tag

    cursos = banco.cursos.find(
        filtros,
        {"modulos": 0}
    )

    return list(cursos)


def adicionar_modulo(curso_id, modulo):
    """
    Adiciona um módulo ao curso utilizando $push.
    Mantém os módulos ordenados pelo campo ordem.
    """

    banco = obter_banco()

    resultado = banco.cursos.update_one(
        {"_id": curso_id},
        {
            "$push": {
                "modulos": {
                    "$each": [modulo],
                    "$sort": {"ordem": 1}
                }
            }
        }
    )

    return resultado.modified_count > 0


def matricular_aluno(aluno_id, curso_id):
    """
    Matricula um aluno em um curso.
    Impede matrículas duplicadas e cursos sem vagas.
    """

    banco = obter_banco()

    aluno = banco.alunos.find_one({"_id": aluno_id})
    curso = banco.cursos.find_one({"_id": curso_id})

    if aluno is None:
        raise ValueError("Aluno não encontrado.")

    if curso is None:
        raise ValueError("Curso não encontrado.")

    matricula_existente = banco.matriculas.find_one({
        "aluno_id": aluno_id,
        "curso_id": curso_id
    })

    if matricula_existente:
        raise ValueError("Aluno já está matriculado neste curso.")

    resultado = banco.cursos.update_one(
        {
            "_id": curso_id,
            "vagas": {"$gt": 0}
        },
        {
            "$inc": {"vagas": -1}
        }
    )

    if resultado.modified_count == 0:
        raise ValueError("Curso sem vagas disponíveis.")

    matricula = {
        "_id": f"matricula_{uuid4().hex[:12]}",
        "aluno_id": aluno_id,
        "curso_id": curso_id,
        "data_matricula": datetime.now(timezone.utc),
        "progresso": 0,
        "concluida": False
    }

    try:
        banco.matriculas.insert_one(matricula)

    except Exception:
        banco.cursos.update_one(
            {"_id": curso_id},
            {"$inc": {"vagas": 1}}
        )
        raise

    return matricula


def atualizar_progresso(matricula_id, progresso):
    """
    Atualiza o progresso utilizando $set.
    Marca a matrícula como concluída ao chegar a 100%.
    """

    banco = obter_banco()

    if isinstance(progresso, bool) or not isinstance(progresso, int):
        raise ValueError("O progresso deve ser um número inteiro.")

    if progresso < 0 or progresso > 100:
        raise ValueError("O progresso deve estar entre 0 e 100.")

    resultado = banco.matriculas.update_one(
        {"_id": matricula_id},
        {
            "$set": {
                "progresso": progresso,
                "concluida": progresso == 100
            }
        }
    )

    return resultado.matched_count > 0


def avaliar_matricula(matricula_id, nota):
    """
    Registra uma avaliação de 1 a 5.
    Somente permite avaliar matrículas concluídas.
    """

    banco = obter_banco()

    if isinstance(nota, bool) or not isinstance(nota, int):
        raise ValueError("A nota deve ser um número inteiro.")

    if nota < 1 or nota > 5:
        raise ValueError("A nota deve estar entre 1 e 5.")

    resultado = banco.matriculas.update_one(
        {
            "_id": matricula_id,
            "concluida": True
        },
        {
            "$set": {"nota": nota}
        }
    )

    if resultado.matched_count == 0:
        matricula = banco.matriculas.find_one(
            {"_id": matricula_id}
        )

        if matricula is None:
            raise ValueError("Matrícula não encontrada.")

        raise ValueError("Somente cursos concluídos podem ser avaliados.")

    return True


def remover_aluno(aluno_id):
    """
    Remove um aluno, suas matrículas e devolve
    as vagas dos cursos correspondentes.
    """

    banco = obter_banco()

    aluno = banco.alunos.find_one({"_id": aluno_id})

    if aluno is None:
        return False

    matriculas = list(
        banco.matriculas.find({"aluno_id": aluno_id})
    )

    for matricula in matriculas:
        banco.cursos.update_one(
            {"_id": matricula["curso_id"]},
            {"$inc": {"vagas": 1}}
        )

    banco.matriculas.delete_many({
        "aluno_id": aluno_id
    })

    banco.alunos.delete_one({
        "_id": aluno_id
    })

    return True
