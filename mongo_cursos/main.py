
from mongo_cursos.conexao import obter_banco
from mongo_cursos.repositorio import (
    buscar_cursos,
    matricular_aluno,
    atualizar_progresso,
    avaliar_matricula
)


# ==========================================
# FUNÇÕES DE VALIDAÇÃO
# ==========================================

def ler_opcao(mensagem, opcoes):
    while True:
        valor = input(mensagem).strip()

        if valor in opcoes:
            return valor

        print("Opção inválida! Escolha uma das opções disponíveis.")


def ler_inteiro(mensagem, minimo=None, maximo=None):
    while True:
        valor = input(mensagem).strip()

        try:
            numero = int(valor)

            if minimo is not None and numero < minimo:
                print(f"O valor mínimo permitido é {minimo}.")
                continue

            if maximo is not None and numero > maximo:
                print(f"O valor máximo permitido é {maximo}.")
                continue

            return numero

        except ValueError:
            print("Digite um número inteiro válido.")


def ler_preco(mensagem):
    while True:
        valor = input(mensagem).strip().replace(",", ".")

        try:
            preco = float(valor)

            if preco < 0:
                print("O preço não pode ser negativo.")
                continue

            return preco

        except ValueError:
            print("Digite um preço válido. Exemplo: 249.90")


def ler_item_existente(mensagem, itens, nome):
    while True:
        valor = input(mensagem).strip()

        if not valor:
            print(f"{nome} não pode ficar vazio.")
            continue

        if valor not in itens:
            print(f"{nome} não encontrado! Escolha um valor da lista.")
            continue

        return valor


# ==========================================
# MENU PRINCIPAL
# ==========================================

def mostrar_menu():
    print("\n" + "=" * 45)
    print("          APRENDA+ - CURSOS")
    print("=" * 45)
    print("1. Buscar cursos")
    print("2. Matricular aluno")
    print("3. Atualizar progresso")
    print("4. Avaliar matrícula")
    print("5. Relatórios")
    print("0. Sair")
    print("=" * 45)


# ==========================================
# 1. BUSCAR CURSOS
# ==========================================

def mostrar_cursos():
    banco = obter_banco()

    print("\n=== BUSCAR CURSOS ===")
    print("Deixe o campo vazio para não aplicar o filtro.")

    categorias = banco.cursos.distinct("categoria")
    tags = banco.cursos.distinct("tags")

    print("\nCATEGORIAS DISPONÍVEIS:")

    for categoria_disponivel in categorias:
        print("-", categoria_disponivel)

    while True:
        categoria = input("\nCategoria: ").strip()

        if not categoria:
            categoria = None
            break

        if categoria.isnumeric():
            print("Digite o nome da categoria, não um número.")
            continue

        categoria_encontrada = next((
        item for item in categorias
        if item.casefold() == categoria.casefold()
    ), None)

        if categoria_encontrada is None:
            print("Categoria inexistente! Escolha uma categoria da lista.")
            continue
        
        categoria = categoria_encontrada
        break

    while True:
        preco = input("Preço máximo: ").strip()

        if not preco:
            preco_max = None
            break

        try:
            preco_max = float(preco.replace(",", "."))

            if preco_max < 0:
                print("O preço não pode ser negativo.")
                continue

            break

        except ValueError:
            print("Digite um preço válido. Exemplo: 249.90")

    print("\nTAGS DISPONÍVEIS:")

    for tag_disponivel in sorted(tags):
        print("-", tag_disponivel)

    while True:
        tag = input("\nTag: ").strip()

        if not tag:
            tag = None
            break

        if tag.isnumeric():
            print("Digite o nome da tag, não um número.")
            continue

        if tag not in tags:
            print("Tag inexistente! Escolha uma tag da lista.")
            continue

        break

    try:
        cursos = buscar_cursos(
            categoria=categoria,
            preco_max=preco_max,
            tag=tag
        )

        if not cursos:
            print("\nNenhum curso encontrado com esses filtros.")
            return

        print(f"\nCursos encontrados: {len(cursos)}")

        for curso in cursos:
            print("\n-----------------------------------")
            print("ID:", curso["_id"])
            print("Título:", curso["titulo"])
            print("Categoria:", curso["categoria"])
            print("Preço: R$", curso["preco"])
            print("Carga horária:", curso["carga_horaria"], "horas")
            print("Vagas:", curso["vagas"])
            print("Tags:", ", ".join(curso.get("tags", [])))

    except Exception as erro:
        print("Erro ao buscar cursos:", erro)


# ==========================================
# 2. MATRICULAR ALUNO
# ==========================================

def matricular():
    banco = obter_banco()

    print("\n=== MATRICULAR ALUNO ===")

    alunos = list(
        banco.alunos.find({}, {"nome": 1}).sort("nome", 1)
    )

    if not alunos:
        print("Não existem alunos cadastrados.")
        return

    ids_alunos = {aluno["_id"] for aluno in alunos}

    print("\nALUNOS CADASTRADOS:")

    for aluno in alunos:
        print(f'{aluno["_id"]} - {aluno["nome"]}')

    aluno_id = ler_item_existente(
        "\nID do aluno: ",
        ids_alunos,
        "Aluno"
    )

    cursos = list(
        banco.cursos.find(
            {},
            {"titulo": 1, "vagas": 1}
        ).sort("titulo", 1)
    )

    if not cursos:
        print("\nNão existem cursos cadastrados.")
        return

    ids_cursos = {curso["_id"] for curso in cursos}

    print("\nCURSOS DISPONÍVEIS:")

    for curso in cursos:
        print(
            f'{curso["_id"]} - {curso["titulo"]} '
            f'({curso["vagas"]} vagas)'
        )

    curso_id = ler_item_existente(
        "\nID do curso: ",
        ids_cursos,
        "Curso"
    )

    try:
        matricula = matricular_aluno(aluno_id, curso_id)

        print("\nMatrícula realizada com sucesso!")
        print("ID da matrícula:", matricula["_id"])
        print("Aluno:", matricula["aluno_id"])
        print("Curso:", matricula["curso_id"])
        print("Progresso inicial:", matricula["progresso"], "%")

    except ValueError as erro:
        print("\nNão foi possível realizar a matrícula:", erro)

    except Exception as erro:
        print("\nErro ao realizar matrícula:", erro)


# ==========================================
# 3. ATUALIZAR PROGRESSO
# ==========================================

def atualizar():
    banco = obter_banco()

    print("\n=== ATUALIZAR PROGRESSO ===")

    matriculas = list(banco.matriculas.find())

    if not matriculas:
        print("Não existem matrículas cadastradas.")
        return

    ids_matriculas = {m["_id"] for m in matriculas}

    print("\nMATRÍCULAS:")

    for matricula in matriculas:
        print(
            f'ID: {matricula["_id"]} | '
            f'Aluno: {matricula["aluno_id"]} | '
            f'Curso: {matricula["curso_id"]} | '
            f'Progresso: {matricula["progresso"]}%'
        )

    matricula_id = ler_item_existente(
        "\nID da matrícula: ",
        ids_matriculas,
        "Matrícula"
    )

    progresso = ler_inteiro(
        "Novo progresso (0 a 100): ",
        minimo=0,
        maximo=100
    )

    try:
        resultado = atualizar_progresso(
            matricula_id,
            progresso
        )

        if resultado:
            matricula = banco.matriculas.find_one(
                {"_id": matricula_id}
            )

            print("\nProgresso atualizado com sucesso!")
            print("Matrícula:", matricula["_id"])
            print("Novo progresso:", matricula["progresso"], "%")
            print("Concluída:", matricula["concluida"])

    except Exception as erro:
        print("Erro ao atualizar progresso:", erro)


# ==========================================
# 4. AVALIAR MATRÍCULA
# ==========================================

def avaliar():
    banco = obter_banco()

    print("\n=== AVALIAR MATRÍCULA ===")

    todas_matriculas = list(banco.matriculas.find())

    if not todas_matriculas:
        print("Não existem matrículas cadastradas.")
        return

    matriculas = [
        m for m in todas_matriculas
        if m.get("concluida") is True
    ]

    if not matriculas:
        print("Não existem matrículas concluídas para avaliar.")
        return

    ids_todas = {m["_id"] for m in todas_matriculas}
    ids_concluidas = {m["_id"] for m in matriculas}

    print("\nMATRÍCULAS CONCLUÍDAS:")

    for matricula in matriculas:
        print(
            f'ID: {matricula["_id"]} | '
            f'Aluno: {matricula["aluno_id"]} | '
            f'Curso: {matricula["curso_id"]} | '
            f'Nota atual: {matricula.get("nota", "Sem avaliação")}'
        )

    while True:
        matricula_id = input(
            "\nID da matrícula (ou 0 para voltar): "
        ).strip()

        if matricula_id == "0":
            print("Voltando ao menu principal...")
            return

        if matricula_id not in ids_todas:
            print("\nMatrícula não encontrada! Tente novamente.")
            continue

        if matricula_id not in ids_concluidas:
            print(
                "\nEsta matrícula ainda não foi concluída "
                "e não pode ser avaliada. Tente outra matrícula."
            )
            continue

        break

    nota = ler_inteiro(
        "Nota de 1 a 5: ",
        minimo=1,
        maximo=5
    )

    try:
        resultado = avaliar_matricula(
            matricula_id,
            nota
        )

        if resultado:
            print("\nAvaliação registrada com sucesso!")
            print("Matrícula:", matricula_id)
            print("Nota:", nota)

    except ValueError as erro:
        print("Não foi possível avaliar:", erro)

    except Exception as erro:
        print("Erro ao registrar avaliação:", erro)


# ==========================================
# 5. RELATÓRIO DE CURSOS
# ==========================================

def relatorio_cursos(banco):
    print("\n=== RELATÓRIO DE CURSOS ===")

    pipeline = [
        {
            "$lookup": {
                "from": "matriculas",
                "localField": "_id",
                "foreignField": "curso_id",
                "as": "matriculas"
            }
        },
        {
            "$project": {
                "titulo": 1,
                "categoria": 1,
                "preco": 1,
                "vagas": 1,
                "total_matriculas": {
                    "$size": "$matriculas"
                }
            }
        },
        {"$sort": {"titulo": 1}}
    ]

    cursos = list(banco.cursos.aggregate(pipeline))

    if not cursos:
        print("Nenhum curso cadastrado.")
        return

    for curso in cursos:
        print("\n-----------------------------------")
        print("Curso:", curso["titulo"])
        print("Categoria:", curso["categoria"])
        print("Preço: R$", curso["preco"])
        print("Vagas disponíveis:", curso["vagas"])
        print("Total de matrículas:", curso["total_matriculas"])

    print("\nTotal de cursos:", len(cursos))


# ==========================================
# 6. RELATÓRIO DE MATRÍCULAS
# ==========================================

def relatorio_matriculas(banco):
    print("\n=== RELATÓRIO DE MATRÍCULAS ===")

    pipeline = [
        {
            "$lookup": {
                "from": "alunos",
                "localField": "aluno_id",
                "foreignField": "_id",
                "as": "aluno"
            }
        },
        {
            "$lookup": {
                "from": "cursos",
                "localField": "curso_id",
                "foreignField": "_id",
                "as": "curso"
            }
        },
        {
            "$project": {
                "aluno_id": 1,
                "curso_id": 1,
                "progresso": 1,
                "concluida": 1,
                "nota": 1,
                "nome_aluno": {
                    "$arrayElemAt": ["$aluno.nome", 0]
                },
                "titulo_curso": {
                    "$arrayElemAt": ["$curso.titulo", 0]
                }
            }
        },
        {"$sort": {"nome_aluno": 1}}
    ]

    matriculas = list(banco.matriculas.aggregate(pipeline))

    if not matriculas:
        print("Nenhuma matrícula cadastrada.")
        return

    for matricula in matriculas:
        print("\n-----------------------------------")
        print("ID:", matricula["_id"])
        print("Aluno:", matricula.get("nome_aluno", "Não encontrado"))
        print("Curso:", matricula.get("titulo_curso", "Não encontrado"))
        print("Progresso:", matricula["progresso"], "%")
        print(
            "Concluída:",
            "Sim" if matricula["concluida"] else "Não"
        )
        print("Nota:", matricula.get("nota", "Sem avaliação"))

    print("\nTotal de matrículas:", len(matriculas))


# ==========================================
# 7. RELATÓRIO DE ALUNOS
# ==========================================

def relatorio_alunos(banco):
    print("\n=== RELATÓRIO DE ALUNOS ===")

    pipeline = [
        {
            "$lookup": {
                "from": "matriculas",
                "localField": "_id",
                "foreignField": "aluno_id",
                "as": "matriculas"
            }
        },
        {
            "$project": {
                "nome": 1,
                "email": 1,
                "data_cadastro": 1,
                "total_matriculas": {
                    "$size": "$matriculas"
                }
            }
        },
        {"$sort": {"nome": 1}}
    ]

    alunos = list(banco.alunos.aggregate(pipeline))

    if not alunos:
        print("Nenhum aluno cadastrado.")
        return

    for aluno in alunos:
        print("\n-----------------------------------")
        print("ID:", aluno["_id"])
        print("Nome:", aluno["nome"])
        print("E-mail:", aluno["email"])
        print("Data de cadastro:", aluno.get("data_cadastro", "Não informada"))
        print(
            "Quantidade de matrículas:",
            aluno["total_matriculas"]
        )

    print("\nTotal de alunos:", len(alunos))


# ==========================================
# MENU DE RELATÓRIOS
# ==========================================

def menu_relatorios():
    banco = obter_banco()

    while True:
        print("\n========== RELATÓRIOS ==========")
        print("1. Relatório de cursos")
        print("2. Relatório de matrículas")
        print("3. Relatório de alunos")
        print("0. Voltar")

        opcao = ler_opcao(
            "\nEscolha uma opção: ",
            ["0", "1", "2", "3"]
        )

        if opcao == "1":
            relatorio_cursos(banco)

        elif opcao == "2":
            relatorio_matriculas(banco)

        elif opcao == "3":
            relatorio_alunos(banco)

        elif opcao == "0":
            break


# ==========================================
# EXECUÇÃO PRINCIPAL
# ==========================================

def main():
    try:
        banco = obter_banco()
        banco.command("ping")

        print("\nConexão com MongoDB realizada com sucesso!")

    except Exception as erro:
        print("\nNão foi possível conectar ao MongoDB:", erro)
        return

    while True:
        mostrar_menu()

        opcao = ler_opcao(
            "\nEscolha uma opção: ",
            ["0", "1", "2", "3", "4", "5"]
        )

        if opcao == "1":
            mostrar_cursos()

        elif opcao == "2":
            matricular()

        elif opcao == "3":
            atualizar()

        elif opcao == "4":
            avaliar()

        elif opcao == "5":
            menu_relatorios()

        elif opcao == "0":
            print("\nObrigado por utilizar a Aprenda+!")
            break


if __name__ == "__main__":
    main()
