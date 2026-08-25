pipeline {

    // version 1.1.0 - hotfix* branch support (Publish/Hotfix candidate stage, HOTFIX_TO_* deploy
    //                 flags, jenkinsfile-starter 1.1.0), dead MASTER_TO_PRELIVE flag removed
    // version 1.0.0 - migrated from jenkinsfile-starter for setmy.info-python (multi-module,
    // plain venv+pip monorepo). Maven placeholders from the starter are replaced with real
    // Python lifecycle scripts (see requirements-rules.md / report.md in setmy.info-js for the
    // full language-agnostic spec this implements one row of, and report.md here for this
    // repo's own build history). Every `sh` step below invokes `.venv/bin/python` explicitly,
    // never bare `python` - Jenkins shells aren't "activated" the way an interactive dev shell
    // would be, so scripts/bootstrap.py's own venv must be addressed directly.

    agent any

    environment {
        PATH = "/opt/has/bin:$PATH"

        MASTER_TO_LIVE = 'DEPLOY'

        RELEASE_TO_PRELIVE = 'DEPLOY'

        DEVELOPMENT_TO_TEST = 'DEPLOY'
        RELEASE_TO_TEST = 'DEPLOY'

        DEVELOPMENT_TO_DEV = 'DEPLOY'
        RELEASE_TO_DEV = 'DEPLOY'

        // hotfix* - branched from master, one fix, quick review + the FULL
        // automated test path (nothing is skipped), merged to master, which
        // then deploys live and tags. A hotfix reaches the same
        // pre-production targets a release does and never goes live directly.
        HOTFIX_TO_PRELIVE = 'DEPLOY'
        HOTFIX_TO_TEST = 'DEPLOY'
        HOTFIX_TO_DEV = 'SKIP'
    }

    stages {
        stage('Inspection') {
            parallel {
                stage('Pre-build') {
                    steps {
                        echo 'Pre build inspection and precondition check.'
                        sh 'python3 --version'
                        script {
                            if (!fileExists('README.md')) {
                                error('README.md missing - checkout incomplete or wrong workspace directory')
                            }
                        }
                    }
                }
                stage('Build tools') {
                    steps {
                        echo 'Build tools installation and preparation (venv create + pip install)'
                        sh 'python3 scripts/bootstrap.py'
                    }
                }
            }
        }

        // Everything from here down to and including 'Package' runs on every branch, feature
        // branches included - a developer on a feature branch gets the same build/lint/test/
        // quality feedback as devel/release/master, without ever reaching Publish/Deploy/Tag.

        stage('Preparation') {
            steps {
                echo 'Preparing the workspace to be built.'
                sh '.venv/bin/python scripts/run_workspaces.py clean'
                sh '.venv/bin/python scripts/run_workspaces.py validate'
            }
        }

        stage('Build') {
            steps {
                echo 'Format/lint check (Maven validate phase equivalent)'
                sh '.venv/bin/python scripts/format_check.py'
                sh '.venv/bin/python scripts/lint.py'

                echo 'Resource filtering (Maven generate-resources/process-resources phase equivalent)'
                sh '.venv/bin/python scripts/run_workspaces.py resources -- --profile ci'

                echo 'Build (import smoke-check + build-info.json per module)'
                sh '.venv/bin/python scripts/run_workspaces.py build'

                echo 'Build tooling self-tests (§7.7)'
                sh '.venv/bin/python scripts/tooling_test.py'

                echo 'Unit tests'
                sh '.venv/bin/python scripts/run_workspaces.py test'

                echo 'Integration tests (*IT-equivalent)'
                sh '.venv/bin/python scripts/run_workspaces.py pre-integration-test'
                sh '.venv/bin/python scripts/run_workspaces.py integration-test'
            }
            post {
                // Guaranteed cleanup even if integration-test fails, the same way Maven's
                // failsafe plugin always runs post-integration-test around a possibly failing
                // integration-test goal.
                always {
                    sh '.venv/bin/python scripts/run_workspaces.py post-integration-test'
                }
            }
        }

        stage('E2E') {
            steps {
                echo 'e2e tests, against real running instances (§7.5)'
                sh '.venv/bin/python scripts/run_workspaces.py pre-e2e-test'
                sh '.venv/bin/python scripts/run_workspaces.py e2e-test'
            }
            post {
                always {
                    sh '.venv/bin/python scripts/run_workspaces.py post-e2e-test'
                }
            }
        }

        stage('Quality') {
            steps {
                echo 'Put here mutation tests once a Python mutation-testing tool (e.g. mutmut) is wired in'

                echo 'Coverage, security (pip-audit), artifact verification'
                sh '.venv/bin/python scripts/run_workspaces.py coverage'
                sh '.venv/bin/python scripts/security.py'
                sh '.venv/bin/python scripts/run_workspaces.py verify'

                echo 'Reporting: docs, lint report, coverage report, security report, dependency tree (mvn site equivalent)'
                sh '.venv/bin/python scripts/sbom.py'
                sh '.venv/bin/python scripts/run_workspaces.py site'
                sh '.venv/bin/python scripts/aggregate_site.py'
            }
        }

        stage('System/Acceptance') {
            steps {
                echo 'Put here system tests'
                echo 'Put here acceptance tests'
            }
        }

        stage('Package') {
            steps {
                echo 'Packaging (sdist + wheel via python -m build)'
                sh '.venv/bin/python scripts/run_workspaces.py package'
                sh '.venv/bin/python scripts/run_workspaces.py sign'
            }
        }

        stage('Publish') {
            parallel {
                stage('Release') {
                    when {
                        branch 'master'
                    }
                    steps {
                        echo 'Software release publish steps'
                        sh '.venv/bin/python scripts/run_workspaces.py install-local'
                        sh '.venv/bin/python scripts/run_workspaces.py publish'
                    }
                }
                stage('Snapshot') {
                    when {
                        expression { env.BRANCH_NAME.startsWith('devel') }
                    }
                    steps {
                        echo 'Software snapshot publish steps'
                        sh '.venv/bin/python scripts/run_workspaces.py install-local'
                        sh '.venv/bin/python scripts/run_workspaces.py publish'
                    }
                }
                stage('Hotfix candidate') {
                    when {
                        expression { env.BRANCH_NAME.startsWith('hotfix') }
                    }
                    steps {
                        echo 'Software hotfix-candidate publish steps'
                        sh '.venv/bin/python scripts/run_workspaces.py install-local'
                        sh '.venv/bin/python scripts/run_workspaces.py publish'
                    }
                }
                stage('Release reports') {
                    when {
                        branch 'master'
                    }
                    steps {
                        echo 'Put here reports publishing steps (deploy site/ output)'
                    }
                }
                stage('Snapshot reports') {
                    when {
                        expression { env.BRANCH_NAME.startsWith('devel') }
                    }
                    steps {
                        echo 'Put here reports publishing steps (deploy site/ output)'
                    }
                }
            }
        }

        stage('Deploy') {
            parallel {
                stage('dev') {
                    when {
                        expression {
                            (env.DEVELOPMENT_TO_DEV == 'DEPLOY' && env.BRANCH_NAME.startsWith('devel')) ||
                            (env.RELEASE_TO_DEV == 'DEPLOY' && env.BRANCH_NAME.startsWith('release')) ||
                            (env.HOTFIX_TO_DEV == 'DEPLOY' && env.BRANCH_NAME.startsWith('hotfix'))
                        }
                    }
                    steps {
                        echo 'Development environment installation steps'
                        sh 'DEPLOY_TARGET=dev .venv/bin/python scripts/run_workspaces.py deploy'
                    }
                }
                stage('test') {
                    when {
                        expression {
                            (env.DEVELOPMENT_TO_TEST == 'DEPLOY' && env.BRANCH_NAME.startsWith('devel')) ||
                            (env.RELEASE_TO_TEST == 'DEPLOY' && env.BRANCH_NAME.startsWith('release')) ||
                            (env.HOTFIX_TO_TEST == 'DEPLOY' && env.BRANCH_NAME.startsWith('hotfix'))
                        }
                    }
                    steps {
                        echo 'Test environment installation steps'
                        sh 'DEPLOY_TARGET=test .venv/bin/python scripts/run_workspaces.py deploy'
                    }
                }
                stage('prelive') {
                    when {
                        expression {
                            (env.RELEASE_TO_PRELIVE == 'DEPLOY' && env.BRANCH_NAME.startsWith('release')) ||
                            (env.HOTFIX_TO_PRELIVE == 'DEPLOY' && env.BRANCH_NAME.startsWith('hotfix'))
                        }
                    }
                    steps {
                        echo 'Prelive environment installation steps'
                        sh 'DEPLOY_TARGET=prelive .venv/bin/python scripts/run_workspaces.py deploy'
                    }
                }
                stage('live') {
                    when {
                        expression {
                            env.MASTER_TO_LIVE == 'DEPLOY' && env.BRANCH_NAME == 'master'
                        }
                    }
                    steps {
                        echo 'Production environment installation steps'
                        sh 'DEPLOY_TARGET=live .venv/bin/python scripts/run_workspaces.py deploy'
                    }
                }
            }
        }

        stage('Tag') {
            when {
                branch 'master'
                expression { env.MASTER_TO_LIVE == 'DEPLOY' }
            }
            steps {
                echo 'Put here tagging steps'
            }
        }
    }

    post {
        always {
            sh 'echo "Always"'
        }

        success {
            emailext (
                subject: "Jenkins job: $JOB_NAME, build: $BUILD_NUMBER type: SUCCESSFUL",
                body: "Job: $JOB_NAME, build: $BUILD_NUMBER, url: ${env.BUILD_URL}, git: ${env.GIT_URL}, branch: ${env.GIT_BRANCH} SUCCESSFUL post step",
                recipientProviders: [[$class: 'DevelopersRecipientProvider']]
            )
        }

        failure {
            emailext (
                subject: "Jenkins job: $JOB_NAME, build: $BUILD_NUMBER type: FAILED",
                body: "Job: $JOB_NAME, build: $BUILD_NUMBER, url: ${env.BUILD_URL}, git: ${env.GIT_URL}, branch: ${env.GIT_BRANCH}  FAILED post step",
                recipientProviders: [[$class: 'DevelopersRecipientProvider']]
            )
        }
    }
}
