
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
    }

    environment {
        GATEWAY_URL = 'https://192.168.10.40:8443'
        SERVICE_ID  = '3cb838aa2d51b2d2cf93a3289c8a18c3'
        BUNDLE_FILE = 'exports/V2-CICD-DEMO-import.xml'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'V2 source code checked out from GitHub'
            }
        }

        stage('Prepare Bundle') {
            steps {
                sh '''
                    test -f "$BUNDLE_FILE"
                    echo "Import bundle found"
                '''
            }
        }

        stage('Deploy to Layer7 Gateway') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'layer7-restman-v2',
                        usernameVariable: 'RESTMAN_USER',
                        passwordVariable: 'RESTMAN_PASS'
                    )
                ]) {
                    sh '''
                        set +x

                        HTTP_CODE=$(curl --silent --show-error --insecure \
                          --user "$RESTMAN_USER:$RESTMAN_PASS" \
                          --request PUT \
                          "$GATEWAY_URL/restman/1.0/bundle?defaultAction=NewOrUpdate" \
                          --header "Content-Type: application/xml" \
                          --data-binary "@$BUNDLE_FILE" \
                          --output restman-import-response.xml \
                          --write-out "%{http_code}")

                        echo "RESTMAN HTTP Status: $HTTP_CODE"

                        if [ "$HTTP_CODE" -lt 200 ] || [ "$HTTP_CODE" -ge 300 ]; then
                            echo "Gateway bundle import failed"
                            cat restman-import-response.xml
                            exit 1
                        fi

                        if grep -q 'errorType=' restman-import-response.xml; then
                            echo "Gateway reported bundle mapping errors"
                            cat restman-import-response.xml
                            exit 1
                        fi

                        echo "Bundle import request completed"
                    '''
                }
            }
        }

        stage('Verify Gateway Service') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'layer7-restman-v2',
                        usernameVariable: 'RESTMAN_USER',
                        passwordVariable: 'RESTMAN_PASS'
                    )
                ]) {
                    sh '''
                        set +x

                        curl --silent --show-error --fail --insecure \
                          --user "$RESTMAN_USER:$RESTMAN_PASS" \
                          "$GATEWAY_URL/restman/1.0/services/$SERVICE_ID" \
                          --output service-verification.xml

                        if ! grep -q "$SERVICE_ID" service-verification.xml; then
                            echo "Service verification failed"
                            exit 1
                        fi

                        echo "V2 service successfully retrieved from Gateway"
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'V2 Gateway deployment pipeline completed successfully'
        }
        failure {
            echo 'V2 Gateway deployment failed. Check the console output.'
        }
    }
}
