def run(String cmd) {
    if (isUnix()) {
        sh cmd
    } else {
        bat cmd
    }
}

pipeline {
    agent any

    triggers {
        githubPush()
    }

    environment {
        IMAGE = 'zeinebaissa/bloodcare-backend'
        DOCKER_USER = 'zeinebaissa'
        BASE_URL = 'http://localhost:8082'
        KEYCLOAK_URL = 'http://localhost:8181'
        // Réutilisation du dépôt Maven entre les builds
        MAVEN_OPTS = '-Dmaven.repo.local=C:/Users/lenovo/.m2/repository'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.TAG = env.GIT_COMMIT.take(7)
                }
            }
        }

        stage('Build') {
            steps {
                dir('Blood') {
                    bat 'mvn -B -DskipTests compile'
                }
            }
        }

        stage('Tests unitaires') {
            steps {
                dir('Blood') {
                    bat 'mvn -B test'
                }
            }
        }

        stage('Tests integration') {
            steps {
                dir('Blood') {
                    bat 'mvn -B verify'
                }
            }
        }

        stage('Analyse SonarQube') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    dir('Blood') {
                        bat 'mvn -B sonar:sonar -Dsonar.token=%SONAR_AUTH_TOKEN% -Dsonar.projectKey=BloodCare -Dsonar.coverage.jacoco.xmlReportPaths=target/site/jacoco/jacoco.xml'                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 15, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Package') {
            steps {
                dir('Blood') {
                    bat 'mvn -B -DskipTests package'
                }
            }
        }

        stage('Build des images') {
            steps {
                withCredentials([file(credentialsId: 'env-file', variable: 'ENV_FILE')]) {
                    script {
                        writeFile(file: '.env', text: readFile(env.ENV_FILE))
                    }
                }
                bat 'docker compose build app keycloak'
            }
        }

        stage('Push Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub',
                        usernameVariable: 'DH_USER',
                        passwordVariable: 'DH_TOKEN'
                    )
                ]) {
                    script {
                        if (isUnix()) {
                            sh '''
                                echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                            '''
                        } else {
                            bat '''
                                @echo off
                                echo %DH_TOKEN%| docker login -u %DH_USER% --password-stdin
                            '''
                        }

                        run "docker tag ${env.IMAGE}:${env.TAG} ${env.IMAGE}:latest"
                        run "docker push ${env.IMAGE}:${env.TAG}"
                        run "docker push ${env.IMAGE}:latest"
                    }
                }
            }
        }

        stage('Deploiement') {
            steps {
                // SonarQube n'est pas redéployé
                bat 'docker compose up -d db keycloak app'
                bat 'docker compose ps'
                // Attendre que Keycloak et l'application répondent
                bat 'curl -f -s -o NUL --retry 30 --retry-delay 5 --retry-all-errors %KEYCLOAK_URL%/realms/blood'
                bat 'curl -s -o NUL --retry 30 --retry-delay 5 --retry-all-errors %BASE_URL%'
            }
        }

        stage('Tests fonctionnels') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'ft-account',
                        usernameVariable: 'FT_USERNAME',
                        passwordVariable: 'FT_PASSWORD'
                    )
                ]) {
                    dir('Blood') {
                        bat 'mvn -B -Pfunctional failsafe:integration-test failsafe:verify'
                    }
                }
            }
        }
    }

    post {
        always {
            junit(
                testResults: '**/target/surefire-reports/TEST-*.xml, **/target/failsafe-reports/TEST-*.xml',
                allowEmptyResults: true
            )
            jacoco(
                execPattern: '**/target/jacoco.exec',
                classPattern: '**/target/classes',
                sourcePattern: '**/src/main/java'
            )
            archiveArtifacts(
                artifacts: '**/target/site/jacoco/**',
                allowEmptyArchive: true
            )
        }

        cleanup {
            script {
                if (fileExists('.env')) {
                    if (isUnix()) {
                        sh 'rm -f .env'
                    } else {
                        bat 'del /F /Q .env'
                    }
                }
            }
        }
    }
}