pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/m0rt1z/cicd-demo-app.git',
               description: 'HTTPS-ссылка на собственный Fork')
        string(name: 'GIT_BRANCH', defaultValue: 'master',
               description: 'Ветка для Checkout')
        booleanParam(name: 'RUN_TESTS', defaultValue: true,
                     description: 'Выполнять unit-тесты')
        booleanParam(name: 'DEPLOY', defaultValue: false,
                     description: 'Разрешить локальный деплой через Ansible')
        string(name: 'APP_PORT', defaultValue: '18080',
               description: 'Порт хоста для приложения (публикуется только на 127.0.0.1)')
    }

    environment {
        IMAGE_BASE = 'student-app'
        CONTAINER_NAME = 'student-app'
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    def scmVars = checkout([
                        $class: 'GitSCM',
                        branches: [[name: "*/${params.GIT_BRANCH}"]],
                        userRemoteConfigs: [[url: params.REPO_URL]]
                    ])
                    env.GIT_COMMIT_FULL = scmVars.GIT_COMMIT
                    env.GIT_COMMIT_SHORT = scmVars.GIT_COMMIT.substring(0, 7)
                    env.GIT_BRANCH_NAME = scmVars.GIT_BRANCH
                    echo "Branch: ${params.GIT_BRANCH} (${scmVars.GIT_BRANCH})"
                    echo "Commit SHA: ${scmVars.GIT_COMMIT} (short ${env.GIT_COMMIT_SHORT})"
                    echo "Build number: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    ['README.md', 'requirements.txt', 'Dockerfile', 'src', 'tests',
                     'ansible/deploy.yml'].each { path ->
                        if (!fileExists(path)) {
                            error "Required file or directory missing: ${path}"
                        }
                    }
                    if (!params.REPO_URL?.trim()) {
                        error 'REPO_URL must not be empty'
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error 'GIT_BRANCH must not be empty'
                    }
                    if (!(params.APP_PORT ==~ /\d+/)) {
                        error "APP_PORT must be an integer, got: '${params.APP_PORT}'"
                    }
                    int port = params.APP_PORT.toInteger()
                    if (port < 1024 || port > 65535) {
                        error "APP_PORT must be within 1024-65535, got: ${port}"
                    }
                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error 'DEPLOY=true requires RUN_TESTS=true: ' +
                              'refusing to deploy code that was not tested'
                    }
                    env.APP_IMAGE = "${IMAGE_BASE}:${env.BUILD_NUMBER}-${env.GIT_COMMIT_SHORT}"
                    echo "Validation OK. Image tag: ${env.APP_IMAGE}"
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --quiet --disable-pip-version-check -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS }
            }
            steps {
                sh '''
                    .venv/bin/coverage run -m unittest discover -s tests
                    .venv/bin/coverage xml -o coverage.xml
                    .venv/bin/coverage report
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh '''
                    docker build -t "$APP_IMAGE" -t "$IMAGE_BASE:latest" .
                    {
                        echo "Build number: $BUILD_NUMBER"
                        echo "Commit SHA: $GIT_COMMIT_FULL"
                        echo "Branch: $GIT_BRANCH_NAME"
                        echo "Image: $APP_IMAGE"
                    } > build-info.txt
                    cat build-info.txt
                '''
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY && params.RUN_TESTS }
            }
            steps {
                sh '''
                    ansible-playbook --syntax-check ansible/deploy.yml
                    ansible-playbook ansible/deploy.yml \
                        -e "image=$APP_IMAGE" \
                        -e "app_port=$APP_PORT" \
                        -e "container_name=$CONTAINER_NAME"
                '''
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY && params.RUN_TESTS }
            }
            steps {
                sh '''
                    curl --fail --silent --show-error "http://127.0.0.1:$APP_PORT/health"
                    echo
                    curl --fail --silent "http://127.0.0.1:$APP_PORT/add?a=2&b=3"
                    echo
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml',
                             allowEmptyArchive: true, fingerprint: true
        }
        success {
            echo 'PIPELINE SUCCESS: see build-info.txt and coverage.xml in Artifacts'
        }
        failure {
            echo 'PIPELINE FAILURE: the failing stage above explains the reason; ' +
                 'Build Image and Deploy are skipped when Checkout/Lint/Test fail'
        }
    }
}
