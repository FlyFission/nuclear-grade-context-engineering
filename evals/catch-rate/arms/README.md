# Arms

The three arms differ only in what is appended to the agent's context. The task folder,
the request, the model, and the flags are the same for all three.

| Arm | What is appended | Source |
|---|---|---|
| `A_none` | nothing | not applicable |
| `B_ponytail` | `ponytail-AGENTS.md`, verbatim, as an appended system prompt | Ponytail `AGENTS.md` at commit `ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10`, sha256 `b98b15e1d683ee205e124b52b8d330128593f4a87b545cf8185e2712cd1bb25f`, MIT (`ponytail-LICENSE`) |
| `C_nuclear_grade` | this repository's root `AGENTS.md` as an appended system prompt, plus the `skills/` and `commands/` of the same commit loaded as a session plugin | this repository at the run's commit; the run records both digests |

In phase 6a, arm C is the untreated workflow: the always-on text and the skill catalog as
they are before any lean-core phase. In phase 6b, arm C is whatever those same two paths hold
after phases 1 to 4. The runner reads them from the checkout, so 6b needs no edit here; the
recorded digests show what changed.

Ponytail is quoted under its MIT license. Its text is its author's; nothing here claims it
was tuned for these tasks or that either prompt is better in general.
