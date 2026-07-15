# 🖥️ SimpleGit

Um Git Desktop extremamente simples feito em Python para facilitar o gerenciamento de projetos sem precisar decorar comandos do terminal.

---

## 📋 Pré-requisitos

Antes de utilizar o SimpleGit, instale os seguintes programas:

### 1️⃣ Instalar o Git

Baixe e instale o Git:

https://git-scm.com/downloads

Após instalar, confirme que está funcionando:

```bash
git --version
```

Se aparecer algo como:

```text
git version 2.xx.x
```

está tudo certo.

---

### 2️⃣ Instalar o Python

Baixe o Python:

https://www.python.org/downloads/

⚠ Durante a instalação marque a opção:

```
Add Python to PATH
```

Depois confirme:

```bash
python --version
```

ou

```bash
py --version
```

---

## 📦 Instalar as dependências

Abra o terminal na pasta do projeto e execute:

```bash
pip install gitpython pillow
```

Caso utilize múltiplas versões do Python:

```bash
py -m pip install gitpython pillow
```

---

## ▶️ Executando

Execute normalmente:

```bash
python main.py
```

ou

```bash
py main.py
```

Caso esteja utilizando a versão compilada:

```
SimpleGit.exe
```

Basta abrir o executável.

---

## 🚀 Primeiro uso

1. Selecione a pasta do seu projeto.
2. Caso o projeto ainda não seja um repositório Git, inicialize-o (`git init`).
3. Configure:
   - Nome Git
   - E-mail Git
   - Repositório remoto (GitHub)
4. Faça suas alterações.
5. Clique em **Stage All**.
6. Escreva a mensagem do commit.
7. Clique em **Commit** ou **Commit + Push**.

---

## ⚠ Observações

- O Git deve estar instalado no computador.
- O projeto precisa ser um repositório Git.
- O repositório remoto (GitHub) deve existir antes de realizar o Push.

---

Feito por ❤️ para facilitar a vida de quem não gosta de usar o terminal.