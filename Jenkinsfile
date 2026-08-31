pipeline {

    agent any

    environment {
        COMPOSE_PROJECT_NAME = "food-image-rag"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Create Environment') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'project-env',
                        variable: 'PROJECT_ENV'
                    )
                ]) {
                    sh '''
                        cp "$PROJECT_ENV" .env
                    '''
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker compose build
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker compose down
                    docker compose up -d
                '''
            }
        }

        stage('Status') {
            steps {
                sh '''
                    docker compose ps
                '''
            }
        }
    }

    post {

        success {
            echo '배포 성공'
        }

        failure {
            echo '배포 실패'
        }

        always {
            sh '''
                rm -f .env
            '''
        }
    }
}