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
                    string(
                        credentialsId: 'OPENAI_API_KEY',
                        variable: 'OPENAI_API_KEY'
                    )
                ]) {

                    sh '''
                        cat > .env <<EOF
OPENAI_API_KEY=${OPENAI_API_KEY}
OPENAI_MODEL=gpt-5-mini
EOF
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