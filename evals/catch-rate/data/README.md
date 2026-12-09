# Round data

One folder per round. Each run folder holds `meta.json`, `final.txt`, `transcript.txt`,
`diff.patch`, `work/` (the task folder after the agent stopped), and `score.json`. The code under
`work/` was written by the agent being measured; it is evidence, not repository code, and the
linter skips it. A round folder may also hold `adjudications.json` (rulings) and `NOTES.md`
(anything redone and why).
