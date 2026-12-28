# Contributing to Genset Trace

## Start here

1. Pick an [open beginner issue](https://github.com/michelzissa/genset-trace/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) or a [larger task](https://github.com/michelzissa/genset-trace/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22%20-label%3A%22good%20first%20issue%22). Check the comments and linked pull requests first. Leave a short note with your plan so others can choose a different problem. If you're stuck, share a minimal example and the result you expected in the issue.
2. [Fork the repository](https://github.com/michelzissa/genset-trace/fork), clone your fork and create a branch. Use the checks below to get a baseline before changing code.
3. Reproduce the problem using made-up data. Add a test that catches it and make the smallest useful change. For a documentation example, run the commands exactly as printed.
4. Open a pull request from your branch to `michelzissa/genset-trace:main`. Link the issue, explain the result and include the checks you ran. Keep discussion and follow-up changes in the same pull request.

| Area | Start here | Test file |
| --- | --- | --- |
| CSV parsing and terminal output | [Command-line interface](genset_trace/__main__.py) | [CLI tests](tests/test_interface.py) |
| Power balance, intervals and daily totals | [Estimator](genset_trace/__init__.py) | [Core tests](tests/test_core.py) |
| Matching dates with a meter | [Comparison logic](genset_trace/__init__.py) | [Meter tests](tests/test_interface.py) |
| Home Assistant | [Blueprint](home-assistant/generator_power.yaml) | [Simulated sensors](tests/test_blueprint.py) |

## Where help is most useful

- **Inverter exports.** Try the column mapping with a real export offline. If the file needs another transformation, show the format with made-up readings, explain the units and signs, and add a small conversion test. For separate charge and discharge columns, for example, the importer must preserve the direction of net power.
- **Home Assistant.** Compare the template sensor with a separate meter during a load change. If a delay between sensor updates causes spikes, describe the timing with a synthetic sequence and show how a proposed fix affects a real generator start.
- **Missing measurements.** Demonstrate a time, clock or coverage issue with a short sequence. State the expected unknown seconds, runtime and energy. Add a regression test for a confirmed bug.
- **Meter comparison.** Try the daily comparison with data from your own system. Propose a reproducible improvement if your meter resets, changes units or has incomplete coverage.

Avoid sending real exports, credentials, serial numbers, precise locations or screenshots containing account details. Do not submit raw diagnostic files. Use invented data with the same shape and units.

## Run the checks

From the project root, run the following in a Python 3.10+ environment.

```sh
python -m pip install Jinja2 PyYAML tzdata
python -m unittest discover -s tests -v
python -m genset_trace examples/hybrid.csv --timezone Europe/Helsinki --json
```

The example should report two runs with 1.3 kWh in total and 10 minutes of unknown time. To work on just one test file, run `python -m unittest discover -s tests -p "test_interface.py" -v` and replace the filename as needed.

Jinja2 and PyYAML are for the simulated blueprint tests. The command-line tool has no third-party runtime requirements on a system with time zone data.

## Submit a pull request

Keep each change focused on one problem. Include the reason, the smallest synthetic reproduction, the expected output and the checks you ran. Describe any hardware checks separately from simulations. Review generated code and identify any AI assistance in the description. Changes that affect the estimate should explain their effect on existing inputs.
