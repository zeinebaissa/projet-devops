
def run(String cmd) {
    if (isUnix()) {
        sh cmd
    } else {
        bat cmd
    }
}

pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        timestamps()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE = 'zeinebaissa/bloodcare-backend'
        DOCKER_USER = 'zeinebaissa'
        BASE_URL = 'http://localhost:8082'
        KEYCLOAK_URL = 'http://localhost:8181'
        MAVEN_OPTS = '-Dmaven.repo.local=C:/Users/lenovo/.m2/repository'
    }

    stages {

        // 1. CHECKOUT
        stage('Checkout') {
            steps {
                checkout scm

                script {
                    env.TAG = env.GIT_COMMIT.take(7)
                    echo "Docker image tag: ${env.TAG}"
                }
            }
        }

        // 2. BUILD
        stage('Build') {
            steps {
                dir('Blood') {
                    bat 'mvn -B -DskipTests compile'
                }
            }
        }

        // 3. UNIT TESTS
        stage('Tests unitaires') {
            steps {
                dir('Blood') {
                    bat 'mvn -B test'
                }
            }
        }

        // 4. INTEGRATION TESTS
        stage('Tests integration') {
            steps {
                dir('Blood') {
                    bat 'mvn -B verify'
                }
            }
        }

        // 5. SONARQUBE
        stage('Analyse SonarQube') {
            steps {
                dir('Blood') {
                    withSonarQubeEnv('SonarQube') {
                        bat '''
                            mvn -B sonar:sonar ^
                            -Dsonar.projectKey=bloodcare ^
                            -Dsonar.coverage.jacoco.xmlReportPaths=target/site/jacoco/jacoco.xml
                        '''
                    }
                }
            }
        }

        // 6. QUALITY GATE
        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        // 7. PACKAGE
        stage('Package') {
            steps {
                dir('Blood') {
                    bat 'mvn -B -DskipTests package'
                }
            }
        }

        // 8. BUILD DOCKER IMAGES
        stage('Build des images') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'env-file',
                        variable: 'ENV_FILE'
                    )
                ]) {
                    script {
                        writeFile(
                            file: '.env',
                            text: readFile(env.ENV_FILE)
                        )
                    }
                }

                withEnv([
                    "TAG=${env.TAG}",
                    "DOCKER_USER=${env.DOCKER_USER}"
                ]) {
                    bat 'docker compose build app keycloak'
                }
            }
        }

        // 9. PUSH DOCKER HUB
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
                                echo "$DH_TOKEN" |
                                docker login -u "$DH_USER" --password-stdin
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

        // 10. DEPLOYMENT
        stage('Deploiement') {
            steps {
                withEnv([
                    "TAG=${env.TAG}",
                    "DOCKER_USER=${env.DOCKER_USER}"
                ]) {
                    bat 'docker compose up -d'
                    bat 'docker compose ps'
                }
            }
        }

        // 11. FUNCTIONAL TESTS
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
                        bat '''
                            mvn -B -Pfunctional ^
                            failsafe:integration-test ^
                            failsafe:verify
                        '''
                    }
                }
            }
        }
    }

    // POST ACTIONS
    post {
        always {
            junit(
                testResults: 'Blood/target/surefire-reports/TEST-*.xml, Blood/target/failsafe-reports/TEST-*.xml',
                allowEmptyResults: true
            )

            jacoco(
                execPattern: 'Blood/target/jacoco.exec',
                classPattern: 'Blood/target/classes',
                sourcePattern: 'Blood/src/main/java'
            )

            archiveArtifacts(
                artifacts: 'Blood/target/site/jacoco/**',
                allowEmptyArchive: true
            )
        }

        cleanup {
            script {
                if (fileExists('.env')) {
                    bat 'del /F /Q .env'
                }
            }
        }
    }
}
