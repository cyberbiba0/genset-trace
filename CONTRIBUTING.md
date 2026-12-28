# Contributing to Genset Trace

A useful first contribution starts with a measurement problem you can reproduce. You can open an issue before writing code so we can agree on the expected result. If you have an inverter and no separate generator meter, it still helps to show a case where another source could be mistaken for a generator.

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

Jinja2 and PyYAML are for the simulated blueprint tests. The command-line tool has no third-party runtime requirements on a system with time zone data.

## Submit a pull request

Keep each change focused on one problem. Include the reason, the smallest synthetic reproduction, the expected output and the checks you ran. Describe any hardware checks separately from simulations. Review generated code and identify any AI assistance in the description. Changes that affect the estimate should explain their effect on existing inputs.
