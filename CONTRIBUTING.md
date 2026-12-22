# Contributing

## Development setup

- Python 3.10 or newer for the simulator and Python tests.
- CMake 3.20 or newer plus a C++17 compiler for the reference implementation.
- No Python runtime packages are required.

## Verify a change

~~~bash
python -m compileall -q src tests main.py
python -m unittest discover -s tests -v
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

The GitHub Actions workflow also runs Ruff, Python tests on versions 3.10 through 3.13, C++ build/tests, and the CLI smoke test. CodeQL checks Python and C++.

## Design requirements

- Keep simulations deterministic for the same scenario and seed.
- Validate external scenario data and reject unknown fields.
- Preserve per-approach and aggregate vehicle conservation.
- Do not serve vehicles during yellow or all-red.
- Keep the signal event timeline consistent with state transitions.
- Add tests for every new decision rule, metric, and edge case.
- Do not add live signal hardware control or imply that this model is certified for public-road use.

Use Conventional Commit messages such as `feat:`, `fix:`, `test:`, and `docs:`. Keep pull requests focused and include the verification commands and results.
