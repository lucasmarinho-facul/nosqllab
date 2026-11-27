# Aprenda+ — Catálogo de Cursos com MongoDB

## 1. Sobre o projeto

Este projeto implementa o banco de dados da plataforma Aprenda+, utilizando MongoDB e Python com a biblioteca PyMongo.

O sistema permite cadastrar e consultar cursos, realizar matrículas, atualizar o progresso dos alunos, registrar avaliações e gerar relatórios para acompanhamento da plataforma.

## 2. Tecnologias utilizadas

- Python
- MongoDB Atlas
- PyMongo
- Faker
- Python-dotenv

## 3. Estrutura do projeto

```text
nosqllab/
│
├── mongo_cursos/
│   ├── __init__.py
│   ├── conexao.py
│   ├── modelagem.py
│   ├── seed.py
│   ├── repositorio.py
│   └── main.py
│
├── example.env
├── .gitignore
├── requirements.txt
├── README.md
```

## 4. Configuração do ambiente

### Pré-requisitos

- Python instalado.
- Conta no MongoDB Atlas.
- Acesso à internet para conectar ao banco de dados.

### Criar o ambiente virtual

Na pasta principal do projeto, execute:

```bash
python -m venv .venv
```

Ative o ambiente virtual conforme seu sistema operacional.

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
.venv\Scripts\activate.bat
```

**Linux ou macOS:**

```bash
source .venv/bin/activate
```

### Instalar as dependências

Com o ambiente virtual ativado, execute:

```bash
python -m pip install -r requirements.txt
```

Esse comando instala todas as bibliotecas necessárias para executar o projeto.

### Configuração da conexão

O projeto disponibiliza o arquivo `example.env` como modelo para configurar a conexão com o MongoDB Atlas.

Faça uma cópia desse arquivo e renomeie para `.env`, na raiz do projeto.

O arquivo `.env` deve conter:

```env
MONGO_URI=sua_string_de_conexao
MONGO_DB=aprendamais
```

**Descrição das variáveis:**

- `MONGO_URI`: endereço de conexão com o MongoDB Atlas, fornecido pela plataforma.
- `MONGO_DB`: nome do banco de dados utilizado pelo projeto. Neste caso, `aprendamais`.

Substitua `sua_string_de_conexao` pela URI fornecida pelo MongoDB Atlas, utilizando suas próprias credenciais.

O arquivo `.env` contém informações privadas e não deve ser enviado ao GitHub. Já o `example.env` pode ser disponibilizado, pois contém apenas valores de exemplo.

## 5. Como executar

Execute os comandos a partir da raiz do projeto, mantendo o ambiente virtual ativado.

### Configurar as coleções e validações

```bash
python -m mongo_cursos.modelagem
```

Cria as coleções `cursos`, `alunos` e `matriculas`, configura as validações e os índices.

Também demonstra a rejeição de um curso com preço negativo.

### Popular o banco de dados

```bash
python -m mongo_cursos.seed
```

A carga inicial gera:

- 30 cursos distribuídos em 5 categorias;
- 10 alunos;
- 30 matrículas.

Os dados são gerados com a biblioteca Faker e o módulo random. O script utiliza os identificadores dos documentos para evitar duplicações em novas execuções.

### Executar o sistema

```bash
python -m mongo_cursos.main
```

O menu permite:

- Buscar cursos utilizando filtros opcionais de categoria, preço e tag.
- Matricular alunos em cursos.
- Atualizar o progresso das matrículas.
- Avaliar matrículas concluídas.
- Consultar os três relatórios da plataforma: cursos, alunos e matrículas.

## 6. Justificativa da modelagem

O banco de dados foi dividido em três coleções: `cursos`, `alunos` e `matriculas`.

### Coleção cursos

Armazena informações como título, categoria, carga horária, preço, vagas, tags, instrutor e módulos.

Os módulos e as informações do instrutor foram embutidos no documento do curso porque fazem parte da sua estrutura e normalmente são consultados junto com ele.

Essa escolha facilita a recuperação das informações sem precisar realizar consultas adicionais.

### Coleção alunos

Armazena nome, e-mail e data de cadastro dos alunos.

Foi criado um índice único para o e-mail, impedindo que dois alunos sejam cadastrados com o mesmo endereço.

### Coleção matriculas

Armazena as matrículas separadamente, utilizando `aluno_id` e `curso_id` para referenciar os documentos correspondentes.

Essa escolha permite que um aluno tenha várias matrículas e que um curso receba matrículas de vários alunos, sem duplicar os dados dos cursos ou dos alunos.

Também foi criado um índice composto único para impedir que um aluno se matricule duas vezes no mesmo curso.

### Limite de 16 MB

O MongoDB possui um limite de 16 MB por documento BSON.

Os módulos foram embutidos porque fazem parte da estrutura do curso e são consultados junto com ele. Entretanto, se um curso possuísse uma quantidade muito grande de módulos e aulas, seria necessário avaliar a separação dessas informações em outras coleções.

As matrículas foram armazenadas separadamente porque podem aumentar conforme novos alunos se matriculam. Essa escolha evita o crescimento excessivo dos documentos de cursos e facilita a consulta e atualização individual das matrículas.

## 7. Pergunta do desafio

**Em que situação embutir as matrículas dentro do documento do curso seria um erro de modelagem?**

Embutir as matrículas dentro do documento do curso seria um erro quando existisse uma grande quantidade de alunos matriculados ou quando as matrículas precisassem ser consultadas e atualizadas individualmente.

Isso poderia aumentar excessivamente o tamanho do documento, aproximando-o do limite de 16 MB do MongoDB, além de dificultar as operações de consulta e atualização.

Por esse motivo, as matrículas foram armazenadas em uma coleção própria, utilizando referências para os cursos e alunos.

## 8. Regras de negócio implementadas

- Cursos não podem ter preço negativo ou quantidade de vagas negativa.
- Cursos precisam possuir título, categoria, preço, vagas e módulos.
- Alunos possuem e-mail único.
- Um aluno não pode se matricular duas vezes no mesmo curso.
- Cursos sem vagas disponíveis não aceitam novas matrículas.
- A matrícula começa com progresso de 0%.
- Ao atingir 100% de progresso, a matrícula é marcada como concluída.
- Somente matrículas concluídas podem receber avaliações.
- As avaliações devem possuir notas de 1 a 5.
- Ao remover um aluno, suas matrículas também são removidas e as vagas correspondentes são devolvidas aos cursos.
