pipeline {
    agent any

    environment {
        DOCKER_USER = "your_dockerhub_username"
        GIT_REPO    = "https://github.com/your_github_username/three-tier-devops-app.git"
        IMAGE_TAG   = "${BUILD_NUMBER}"
        DB_HOST     = "your-rds-endpoint.ap-south-1.rds.amazonaws.com"
        DB_USER     = "admin"
        DB_NAME     = "appdb"
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main', url: "${GIT_REPO}"
            }
        }

        stage('Build & Push Docker Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKER_PASS_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh '''
                        docker build -t ${DOCKER_USER}/3tier-app:${IMAGE_TAG} .
                        echo "${DOCKER_PASS}" | docker login -u "${DOCKER_USER}" --password-stdin
                        docker push ${DOCKER_USER}/3tier-app:${IMAGE_TAG}
                    '''
                }
            }
        }

        stage('Deploy to Private App Servers via Ansible') {
            steps {
                withCredentials([string(credentialsId: 'rds-password', variable: 'DB_PASS')]) {
                    sh '''
                        ANSIBLE_HOST_KEY_CHECKING=False ansible-playbook -i ansible/hosts.ini ansible/deploy.yml \
                        --extra-vars "docker_user=${DOCKER_USER} build_number=${IMAGE_TAG} db_host=${DB_HOST} db_user=${DB_USER} db_pass=${DB_PASS}"
                    '''
                }
            }
        }
    }
}