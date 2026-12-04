
# 🚀 CI/CD Demo App (Python)

![CI](https://github.com/ThisIsMikeyS/cicd-demo-app/actions/workflows/python-app.yml/badge.svg)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)
![Lint](https://img.shields.io/badge/lint-passing-brightgreen.svg)
![Last Commit](https://img.shields.io/github/last-commit/ThisIsMikeyS/cicd-demo-app)
[![codecov](https://codecov.io/gh/ThisIsMikeyS/cicd-demo-app/branch/main/graph/badge.svg)](https://codecov.io/gh/ThisIsMikeyS/cicd-demo-app)


A minimal Python project to demonstrate continuous integration (CI) and code quality enforcement using GitHub Actions, `unittest`, `coverage.py`, and `flake8`.

---

## ✨ Features

- ✅ Basic Python calculator module (`add`, `subtract`, `multiply`, `divide`)
- 🧪 Unit-tested with `unittest`
- 📊 Coverage reporting via `coverage.py`
- 🧼 Linting enforced using `flake8` for code quality
- 🔁 CI pipeline with GitHub Actions
- 🛠 Compatible with Visual Studio 2022 on Windows 11

---

## 📁 Project Structure

```
CICDDemoApp/
├── src/
│   └── calculator.py            # Application logic
├── tests/
│   └── test_calculator.py       # Unit tests
├── .github/
│   └── workflows/
│       └── python-app.yml       # CI/CD pipeline config
├── .coveragerc                  # Coverage config
├── .flake8                      # Flake8 linting config
├── requirements.txt             # Project dependencies
├── README.md                    # Project documentation
├── LICENSE                      # MIT License
```

---

## 🧪 Running the Tests Locally

```bash
# Run unit tests
python -m unittest discover -s tests

# Run tests with coverage
coverage run -m unittest discover -s tests
coverage report
```

---

## 🧼 Lint Check (flake8)

```bash
flake8 src tests
```

---

## ⚙️ CI/CD Pipeline (GitHub Actions)

This repo includes a GitHub Actions workflow that:

- Runs on `push` and `pull_request` to `main`
- Installs Python 3.10
- Installs dependencies from `requirements.txt`
- Runs `flake8` for code linting
- Runs `unittest` with coverage tracking
- Fails the build if linting or tests fail

Workflow location:

```
.github/workflows/python-app.yml
```

---

## 🚀 Getting Started (Development)

### Prerequisites

- Python 3.10+
- GitHub account
- (Optional) Visual Studio 2022 with Python development tools

### Clone and Run

```bash
git clone https://github.com/ThisIsMikeyS/cicd-demo-app.git
cd cicd-demo-app
python src/calculator.py
```

---

## 🧑‍💻 Author

**Michael Saunders**  
Freelance Software & Systems Developer | Technical Writer  
[LinkedIn](https://www.linkedin.com/in/michael-saunders-805785128/) · [GitHub](https://github.com/ThisIsMikeyS)

---

## 📚 License

This project is licensed under the MIT License – see the `LICENSE` file for details.

---

## Локальный CI/CD: Jenkins + Docker + Ansible (практическая работа №2)

Всё выполняется в одной Linux-среде: Jenkins, Docker Engine, Docker CLI и Ansible
находятся на одном хосте. Вторая ВМ и SSH не используются, образ никуда не
переносится (`docker save`/`load` не нужен) — он уже в локальном Docker Engine.

### Структура, добавленная для работы

```
├── src/app.py            HTTP-обёртка над src/calculator.py (stdlib http.server)
├── tests/test_http.py    тесты HTTP-логики (без постоянного фонового сервера)
├── Dockerfile            python:3.12-slim, непривилегированный пользователь, HEALTHCHECK
├── .dockerignore         .git, .venv, __pycache__, coverage-файлы, tests, ansible
├── Jenkinsfile           Declarative Pipeline (единственный экземпляр — здесь, в Git)
└── ansible/deploy.yml    деплой на localhost (connection: local)
```

### Проверка вручную

```bash
python3 -m unittest discover -s tests -v
coverage run -m unittest discover -s tests
coverage xml -o coverage.xml
flake8 src tests
```

### Docker

```bash
docker build -t student-app:local .
docker run --rm -d --name student-app -p 127.0.0.1:18080:8080 student-app:local
curl http://127.0.0.1:18080/health
curl "http://127.0.0.1:18080/add?a=2&b=3"
```

### Ansible (деплой на localhost)

```bash
ansible-playbook --syntax-check ansible/deploy.yml
ansible-playbook ansible/deploy.yml -e image=student-app:local -e app_port=18080
```

Playbook использует `hosts: localhost`, `connection: local`, `gather_facts: false`
и модуль `community.docker.docker_container` с постоянным именем контейнера
`student-app`. Сервис доступен только на `127.0.0.1:APP_PORT`.

### Как остановить и удалить только свой учебный контейнер

```bash
docker stop student-app
docker rm student-app
```

### Почему здесь не нужен SSH

Jenkins собирает образ тем же `docker` CLI, который обращается к тому же
локальному Docker Engine. Ansible запускается на этом же хосте
(`connection: local`), поэтому образ не нужно никуда передавать: он уже доступен
локально. Ключи, inventory удалённого хоста и `docker save`/`load` не требуются.

### Как проверяется идемпотентность

`docker_container` сравнивает желаемую конфигурацию с фактической. Повторный
запуск playbook с тем же тегом образа и тем же портом не создаёт второй контейнер
и не перезапускает существующий. Новый контейнер поднимается только когда меняется
тег образа (например, номер сборки) или порт. Проверить:

```bash
docker ps --filter name=student-app --format '{{.Names}} {{.Image}} {{.Ports}}'
ansible-playbook ansible/deploy.yml -e image=student-app:local -e app_port=18080 --check
```

### Параметры Jenkins Job

| Параметр | Тип | По умолчанию | Назначение |
|---|---|---|---|
| REPO_URL | String | URL собственного Fork | источник кода для Checkout |
| GIT_BRANCH | String | master | ветка для Checkout |
| RUN_TESTS | Boolean | true | выполнять ли тесты |
| DEPLOY | Boolean | false | разрешать ли локальный деплой |
| APP_PORT | String | 18080 | порт хоста (только 127.0.0.1) |

`DEPLOY=true` при `RUN_TESTS=false` запрещён: pipeline падает на Validate до
развёртывания. Jenkinsfile хранится только в этом репозитории; Job использует
режим «Pipeline script from SCM» и берёт его отсюда, поэтому второй копии
скрипта в конфигурации Job нет.

### Строгая идемпотентность и откат на предыдущий тег

В `docker_container` включены строгие сравнения:

```yaml
comparisons:
  image: strict
  ports: strict
```

Поэтому повторный запуск playbook с тем же тегом образа и тем же портом даёт
`changed=0` и не перезапускает контейнер.

Откат на предыдущий собранный образ выполняется отдельным скриптом, шестой
параметр в Job для этого не нужен:

```bash
./ansible/rollback.sh 18080
```

Скрипт берёт локальные теги вида `student-app:<BUILD_NUMBER>-<SHORT_SHA>`,
выбирает предыдущий по номеру сборки и применяет `ansible/deploy.yml` с этим
тегом. Если локально есть только один тег, скрипт завершается с понятной ошибкой.
