pipeline {
    agent any
    options { disableConcurrentBuilds() }
    environment {
        COMPOSE_PROJECT_NAME = 'food-image-rag'
        // Linux Jenkins: apply deployment-only settings without editing the base Compose file.
        COMPOSE_FILE = 'docker-compose.yml:.jenkins-compose.override.yml'
    }
    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Deployment settings') {
            steps {
                // Match the existing Redis binding so IDE access works through SSH only.
                writeFile file: '.jenkins-compose.override.yml', text: '''services:
  redis:
    ports:
      - "127.0.0.1:6379:6379"
'''
            }
        }
        stage('Environment') {
            steps {
                withCredentials([file(credentialsId: 'project-env', variable: 'PROJECT_ENV')]) {
                    sh '''
                        set +x
                        umask 077
                        cp "$PROJECT_ENV" .env
                        docker compose config --quiet
                    '''
                }
            }
        }
        stage('Build') { steps { sh 'docker compose build --pull' } }
        stage('Authentication tests') {
            steps {
                sh '''
                    docker build -f backend/Dockerfile.test -t food-auth-tests ./backend
                    docker run --rm food-auth-tests
                '''
            }
        }
        stage('Stores and migration') {
            steps {
                sh '''
                    docker compose up -d --wait postgres redis
                    docker compose run --rm --no-deps backend alembic upgrade head
                '''
            }
        }
        stage('Deploy') {
            steps {
                // No down: preserve database volumes and avoid stopping stores on every release.
                sh '''
                    docker compose up -d --wait --wait-timeout 180 backend nginx
                    docker compose exec -T backend python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health', timeout=5)"
                    docker compose ps
                '''
            }
        }
    }
    post {
        always { sh 'rm -f .env .jenkins-compose.override.yml' }
        success { echo '배포 및 인증 저장소 상태 확인 완료' }
        failure { echo '배포 실패. 단계별 로그를 확인하세요. DB 볼륨은 유지됩니다.' }
    }
}
