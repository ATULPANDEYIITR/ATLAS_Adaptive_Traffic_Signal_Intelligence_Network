# Deployment and operations

## Supported operating mode

ATLAS is packaged as a local command-line simulator. It can be run on a developer workstation, a research machine, or a CI runner with Python 3.10+ and, for the C++ reference, CMake 3.20+ plus a C++17 compiler. Runtime execution has no network, database, API credential, or external service requirement.

## Recommended run procedure

1. Review the JSON scenario and confirm its arrival rates and signal assumptions.
2. Run the Python unit/integration suite.
3. Run the CMake build and CTest suite when validating the C++ reference.
4. Run the simulator with an explicit configuration and seed.
5. Archive the JSON output with the scenario file and code revision so the result can be reproduced.
6. Review residual queues as well as throughput and waiting-time metrics; a high served count alone does not establish a good signal plan.

## Continuous integration and security

GitHub Actions runs Python lint/source checks and unit/integration tests on Python 3.10 through 3.13, builds the C++ targets, and executes CTest. CodeQL scans both Python and C++ on changes to `main`, pull requests, and a weekly schedule. Dependabot checks GitHub Actions versions monthly. Workflows use read-only permissions unless a narrowly scoped release workflow needs repository-content write access.

## Release automation

`RELEASE_VERSION` contains a plain semantic version such as `1.0.0`. When a push to `main` has passed both CI and CodeQL, the release workflow checks out the exact tested commit, validates the version, creates the annotated `backup-before-agent` tag at the exact original starter commit if absent, creates an annotated `v<version>` tag if absent, and publishes a GitHub release with generated notes. It does not overwrite an existing tag or release. Bump the version file in a new commit to prepare another release. A failed CI or CodeQL run never publishes a release.

## Operational safety

This repository has no live sensor ingestion, network communications, signal cabinet protocol, authentication layer, fail-safe controller, monitoring service, or deployment environment. Do not connect the simulator or C++ reference directly to traffic lights. Any future field integration must be designed and reviewed independently by qualified traffic-signal engineers and the relevant road authority, with hardware interlocks and fail-safe behavior tested outside this project.
