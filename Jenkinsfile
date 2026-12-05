pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Prepare Environment') {
            steps {
                sh '''
                    set -eu
                    cp /opt/cartify/.env .env
                    chmod 600 .env
                    test -f Dockerfile
                    test -f docker-compose.yml
                '''
            }
        }

        stage('Build and Deploy') {
            steps {
                sh '''
                    set -eu
                    docker compose -p cartify up -d --build
                '''
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    set -eu
                    for i in $(seq 1 30); do
                        if curl -fsS http://localhost:5000/health; then
                            echo "Cartify health check passed"
                            exit 0
                        fi
                        sleep 5
                    done

                    echo "Cartify health check failed"
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'rm -f .env'
        }
    }
}
