def run(String cmd) {
  if (isUnix()) { sh cmd } else { bat cmd }
}

pipeline {
  agent any
  environment { IMAGE = 'zeinebaissa/bloodcare-backend' }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script { env.TAG = env.GIT_COMMIT.take(7) }
      }
    }

    stage('Build des images') {
      steps {
        withCredentials([file(credentialsId: 'env-file', variable: 'ENV_FILE')]) {
          script { writeFile file: '.env', text: readFile(env.ENV_FILE) }
        }
        script { run 'docker compose build app keycloak' }
      }
    }

    stage('Push Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          script {
            if (isUnix()) {
              sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin'
            } else {
              bat '@echo %DH_TOKEN%| docker login -u %DH_USER% --password-stdin'
            }
            run "docker tag ${env.IMAGE}:${env.TAG} ${env.IMAGE}:latest"
            run "docker push ${env.IMAGE}:${env.TAG}"
            run "docker push ${env.IMAGE}:latest"
          }
        }
      }
    }

    stage('Déploiement') {
      steps {
        script { run 'docker compose up -d' }
      }
    }
  }
}