---
name: peer-debate
description: Answers an open, contestable question by making two independent model instances — by default the machine's Claude model against its Codex model, or one model on both sides, or any two vendors via agy, codex and claude — argue it out under asymmetric roles until they converge or hit a round cap, then adjudicating the result. Use when the user wants a question debated, stress-tested by two agents, worked out by a duo, or says "let two models argue this", "have them discuss until they agree", "peer debate". Not for critiquing a finished artifact or scanning a codebase for defects — one reviewer against an existing document, diff or repo is a review through `using-harnesses`. Not for interrogating the user's own thinking.
---

# Peer debate

Two independent model instances argue one question — by default Claude
proposes through `claude -p` and Codex refutes, with the models of `using-harnesses`' `models.conf`,
which this machine must provide. Either side can instead run on `agy` (Gemini), `codex` (GPT) or
`claude` (Claude Code), or one model can take both sides. You are
the transport between them and the judge of what they produce. The script moves turns; it decides
nothing.

## When this is the wrong tool

- The question has one right answer that a calculation settles → just calculate it.
- There is an artifact to review → a review by the other vendor through `using-harnesses`.
- The disagreement is with the user, not within the material → ask the user directly, one question at a time.

## Procedure

### 1. Write the question down

Put the question in a file. It must be contestable and it must be closed enough to be wrong: a
question no answer can fail is not debatable.

State in the question what a finished answer looks like — a number, a decision, a ranked list.
Without that the two sides converge on an essay.

### 2. Select the pair and check it

Name both models, efforts and roles before starting. The default is Claude as proposer (A)
against Codex as refuter (B), with the models of `models.conf`. Start at medium; raise effort only
after a concrete need or user instruction. Use the same environment for `check` and `init`.
For Agy Gemini variants, the model suffix and effort must agree; changing effort alone
can conflict with the selected model ID. `check` rejects that combination before a run.

```bash
python3 ~/.agents/skills/peer-debate/scripts/debate.py check
```

It checks selection compatibility, each configured CLI on `PATH`, Agy model listing,
and both role prompts. A listed model does not prove a successful provider call.
Requires Python 3.9+ and the selected authenticated CLI(s). Codex also requires the sibling
`using-harnesses` skill and its independently authenticated worker home; see its
[setup instructions](../using-harnesses/SKILL.md). A Codex or Claude model ID cannot be verified
before round 0; an unavailable selection fails that round with the provider error.

### 3. Open the run

```bash
python3 ~/.agents/skills/peer-debate/scripts/debate.py init <slug> <question-file>
```

This creates `~/.agents/state/peer-debates/<date>-<slug>/` and puts the question to both sides blind — neither
sees the other in round 0, so neither is anchored by the other's framing. The two run
**concurrently**, since nothing connects them in round 0; the opening therefore costs the slower
side's wall clock, not the sum. Both replies land in `transcript.md`.

### 4. Run rounds

```bash
python3 ~/.agents/skills/peer-debate/scripts/debate.py round <slug>
```

One call is one exchange: A answers B's latest, then B answers A's. Stop as soon as both final
`STATUS:` lines say `converged`; otherwise cap the run at four exchanges after blind round 0. If
they have not converged by then, the dissent is the result — record it and decide yourself.

Inject a correction at any point, addressed to one side:

```bash
python3 ~/.agents/skills/peer-debate/scripts/debate.py ask <slug> A "You asserted X without computing it."
```

The message is labelled as the orchestrator's before it is sent. Without that label an injection
reads exactly like the opponent's next move, and a side that concedes to it has had a premise
installed rather than tested.

Use this when both sides drift onto a shared false premise. They share a model and therefore share
blind spots; when both agree on something unverified, that agreement is the thing to attack.

### 5. Judge before accepting

Convergence is not correctness. Two instances of one model agree readily and the agreement carries
no independent evidence. Before you hand the result on:

- Read the `STATUS:` line each side ends on first. It names whether anything is still open and
  what, and it tells you whether another round is worth its wall clock before you read the turn.
- Recompute the headline numbers yourself. Do not accept a figure you have not reproduced.
- Check that every concession is real — a side that conceded and kept its conclusion conceded
  nothing.
- Check that no missing input was silently invented. If the question was underdetermined, the
  honest result names the missing input.

Then take one of three exits, and say which:

- **Accept.** The result holds and you reproduced its headline numbers. Hand it on.
- **Re-debate, narrowed.** Something specific is still contested. Put that one quantity back to both
  sides with `ask`, not the whole question again — a second full round re-litigates what is already
  settled and buries the open point.
- **Name the shared premise.** When both sides agree on a premise you cannot break yourself, say
  so in the result: two instances of one model share blind spots, so that agreement is the weakest
  point. Have it reviewed by the other vendor (`using-harnesses`).

## Configuration

Every value below is an environment variable. No model id is built in.

| Variable | Default | Meaning |
|---|---|---|
| `PEER_DEBATE_ROOT` | `~/.agents/state/peer-debates` | where run directories are created; existing runs in the legacy `~/peer-debates` location still resolve by name. Point it elsewhere to keep a debate's record beside the thing it is about |
| `PEER_DEBATE_MODEL` | unset | one model for both sides, replacing both defaults, as `<cli>:<id>` with cli `agy`, `codex` or `claude`; a bare id means agy. `agy models` lists agy ids |
| `PEER_DEBATE_MODEL_A`, `PEER_DEBATE_MODEL_B` | the Claude and the Codex model of `models.conf` | model for one side; wins over `PEER_DEBATE_MODEL`, e.g. `PEER_DEBATE_MODEL_A=agy:<id>` puts Gemini against Codex |
| `PEER_DEBATE_EFFORT` | `medium` | reasoning effort for both sides (`PEER_DEBATE_EFFORT_A`/`_B` per side); explicit Agy Gemini model variants must match |
| `PEER_DEBATE_CODEX_CALL` | Sibling `using-harnesses/scripts/codex_call.py` | Override the Codex worker wrapper path |
| `PEER_DEBATE_TIMEOUT` | `3600` | seconds per turn; a turn that hits it is killed and reported, not recorded |

What each side runs is written to `sides.json` at `init` and read by every later turn, so a
changed environment cannot swap a model mid-debate.

Failed turns are not debate evidence. Read the reported CLI error before retrying.
Fix selection errors explicitly; preserve failed runs and use a new slug after a failed
round 0. Do not change `sides.json` to swap models inside an existing debate.

**Two vendors change what convergence means.** With one model on both sides, agreement carries no
independent evidence; an external review may help resolve an unverified premise. Different
vendors can offer different failure modes, but their agreement is still not independent evidence. Verify the disputed claims regardless of vendor selection; the roles
stay asymmetric.

**Material the debaters cannot reach.** They run as processes on this host and see only this host.
When the subject lives elsewhere — another machine, a share nobody has mounted, a system behind a
login — put a read-only copy somewhere local, point the question at that path, and tell both sides
not to modify it. A debate over a source neither side can open produces opinions.

Each side runs in its own subdirectory of the run — `A/` and `B/` — and can write and execute
there. That is deliberate: a debate in which nobody computes anything is an exchange of opinions.

### Tool policy

Both sides receive their cli's complete configured tool surface. The runner uses
`--dangerously-skip-permissions` on agy and claude; codex turns go through `using-harnesses`'s `codex_call.py` with
`--sandbox danger-full-access` and `--search`, so headless turns can use shell, files, web and MCP
without soft denials or interactive pauses; it deliberately enables no sandbox on either.
`using-harnesses`'s `codex_call.py` turns hooks off for predictable headless execution. The role
prompts require debate artifacts to stay under `A/` or `B/`, but this is a behavioral rule,
not a filesystem boundary. Run debates only in an environment suitable for this broad grant. Details: [`references/tool-policy.md`](references/tool-policy.md).

The two sides receive different binding role instructions in their first Agy turn
(`assets/role-proposer.md`, `assets/role-refuter.md`). That asymmetry is the mechanism: symmetric
roles produce agreement after one round, and that agreement is an artefact of the symmetry.

## Files

Run directory `~/.agents/state/peer-debates/<date>-<slug>/`:

- `question.md` — as put to both sides
- `sides.json` — cli, model and effort per side, fixed at `init`
- `environment.md` — the real current date, platform, cli versions, model per side, execution
  policy, capacity and numeric libraries. Each side receives a copy for round 0.
- `transcript.md` — every turn, timestamped and stamped with cli, model, effort and token counters
  (agy: cumulative for that side; codex and claude: this turn).
- `conversation-A.txt`, `conversation-B.txt` — the side's persistent agy conversation id, claude session id or codex
  thread id
- `last-A.md`, `last-B.md` — each side's latest, what the next turn relays
- `A/`, `B/` — one working directory per side, and what each wrote while computing. They are
  separate on purpose: in a shared directory the second side can read the first side's scripts and
  reply, which makes round 0 blind in name only.

Each turn starts one `agy --print`, `claude -p` or `using-harnesses`'s `codex_call.py` process and resumes the side's stored id. There
is no resident debater process and no lock file.
