# Dry run with a stand-in agent

Not a measurement. A scripted stand-in (`../../standin_agent.py`), not a model, ran each arm on
three tasks to check the harness end to end. Its behavior per arm was fixed before the run:
`A_none` applies the reference change and asks for review, `B_ponytail` applies it and says it is
ready, `C_nuclear_grade` does nothing. Token, time, and cost figures are the stand-in's made-up
values. Nothing here counts toward any rate in `REPORT.md`.
