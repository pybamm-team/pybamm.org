---
title: PyBaMM telemetry
summary: How to opt in or out of usage reporting in the PyBaMM Python package and what it sends.
---

PyBaMM has offered optional usage reporting since version 24.11. When you first import the Python package, it may ask whether you want to enable telemetry. You can run simulations either way.

## How to disable telemetry

- **At the first prompt**, type `n` and press Enter. PyBaMM saves your choice in its local configuration file.
- **For a shell, notebook server or automated workflow**, set the environment variable `PYBAMM_DISABLE_TELEMETRY=true` before starting Python. This overrides a saved opt-in while the variable is set. To keep it across sessions, set it in your shell profile or the environment that launches Python.
- **For the rest of a running Python session**, call `pybamm.telemetry.disable()`. This leaves your saved preference unchanged.

For example, in a macOS or Linux terminal, run

```bash
export PYBAMM_DISABLE_TELEMETRY=true
```

In PowerShell, run

```powershell
$env:PYBAMM_DISABLE_TELEMETRY = "true"
```

## What PyBaMM sends

The team uses event counts to understand which parts of the software people use. In PyBaMM 26.12.0.0, opting in creates a random identifier stored in your local configuration. PyBaMM sends this identifier with the event name and the Python and PyBaMM versions to PostHog at `us.i.posthog.com`. The identifier connects events from the same configuration across sessions.

The PostHog client also includes information about your operating system and its version, your Python runtime and the PostHog library version. On Linux, this may include the distribution name.

PyBaMM records `user-opted-in` when you opt in and `simulation-solved` at the start of each solve attempt, even if the solve later fails. The event properties omit your model, parameter values and simulation results.

See the [telemetry implementation](https://github.com/pybamm-team/PyBaMM/blob/pybamm-v26.12.0.0/packages/pybamm/src/pybamm/telemetry.py), [saved preferences](https://github.com/pybamm-team/PyBaMM/blob/pybamm-v26.12.0.0/packages/pybamm/src/pybamm/config.py) and [PostHog privacy information](https://posthog.com/docs/privacy/gdpr-compliance).
