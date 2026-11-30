/*
 * Playwright + Python (pytest) pipeline.
 *
 * Jenkins plugins used: Pipeline, Docker Pipeline, JUnit, Allure Jenkins Plugin, Workspace Cleanup,
 * Timestamper, AnsiColor.
 * Allure: Manage Jenkins > Tools > Allure Commandline > add an installation named "allure".
 *
 * Tests run inside Microsoft's Playwright Python image, which already contains Python, Chromium,
 * Firefox and WebKit plus their system libraries. Keep the image tag in step with playwright in
 * requirements.txt (currently 1.65.2), or the browsers won't match.
 */
pipeline {
    agent {
        docker {
            image 'mcr.microsoft.com/playwright/python:v1.65.2-noble'
            // Recommended by Playwright: shared IPC avoids Chromium running out of memory.
            args '--ipc=host'
        }
    }

    parameters {
        choice(name: 'SUITE', choices: ['smoke', 'regression'], description: 'smoke = tests marked @pytest.mark.smoke; regression = everything')
        choice(name: 'APP', choices: ['all', 'saucedemo', 'todomvc', 'shadymeadows', 'restfulbooker'], description: 'Application to test')
        choice(name: 'BROWSER', choices: ['all', 'chromium', 'firefox', 'webkit'], description: 'Browser to run in (API tests run once, whatever is chosen)')
        string(name: 'KEYWORD', defaultValue: '', description: 'Only run tests matching this pytest -k expression (optional), e.g. "log_out"')
        string(name: 'WORKERS', defaultValue: '2', description: 'Parallel workers (pytest-xdist)')
    }

    options {
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '10'))
        timestamps()
        ansiColor('xterm')
    }

    environment {
        // Turns on CI behaviour in conftest.py: WebKit by default, retries.
        CI = 'true'
        // The container runs as the Jenkins user: no writable home, no write access to the system
        // site-packages, and the image has no venv module. So install into the workspace with --user.
        HOME = "${WORKSPACE}"
        PYTHONUSERBASE = "${WORKSPACE}/.python"
        PATH = "${WORKSPACE}/.python/bin:${env.PATH}"
    }

    stages {
        stage('Install') {
            steps {
                sh 'python --version'
                sh 'pip install --user -r requirements.txt'
            }
        }

        stage('Lint and type check') {
            steps {
                sh 'ruff check .'
                sh 'ruff format --check .'
                sh 'mypy'
            }
        }

        stage('Test') {
            steps {
                script {
                    def args = ["--numprocesses=${params.WORKERS}"]
                    if (params.APP != 'all') {
                        args << params.APP
                    }
                    if (params.BROWSER != 'all') {
                        args << "--browser=${params.BROWSER}"
                    }
                    if (params.SUITE == 'smoke') {
                        args << '-m smoke'
                    }
                    def keyword = params.KEYWORD?.trim()
                    if (keyword) {
                        args << "-k '${keyword.replace("'", "'\\''")}'"
                    }
                    // Don't fail the stage on test failures: the junit step below marks the build
                    // UNSTABLE instead, and the reports still get published.
                    // pytest exit codes: 1 = some tests failed; anything else = the run itself went wrong.
                    def status = sh(script: "pytest ${args.join(' ')}", returnStatus: true)
                    if (status != 0 && status != 1) {
                        error "pytest exited with ${status} (usage error, interrupted, or no tests collected)"
                    }
                }
            }
        }
    }

    post {
        always {
            junit testResults: 'reports/junit.xml', allowEmptyResults: true
            allure results: [[path: 'allure-results']], includeProperties: false, jdk: '', commandline: 'allure'
            // Traces, videos and screenshots of failed tests (open a trace with: playwright show-trace <zip>).
            archiveArtifacts artifacts: 'test-results/**', allowEmptyArchive: true
        }
        cleanup {
            cleanWs()
        }
    }
}
