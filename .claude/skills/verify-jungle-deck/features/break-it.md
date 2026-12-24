# Break it

A student who does not follow the happy path: starts over halfway, has two presentations, goes back a phase, or pastes a whole log. The skill must keep what is recorded and ask when it cannot know.

## Sub-features

- `restart-midway`: a new session in the middle of `grill` continues from `BRIEF.md`.
- `two-briefs`: with two presentations at one level, the skill asks which one.
- `go-back`: "구성부터 다시 하자" in `design` moves the phase back to `grill`.
- `huge-paste`: a pasted log does not become the topic.

## How to get to it (user POV)

- The student closes the session after the opening answer and types `/jungle-deck` again.
- The student calls the skill in a folder that holds two save folders.
- The student changes their mind in `design`.
- The student pastes terminal output as the answer to the opening question.

## Driving it with jdv.py

Persona card: the `clear-plan` card. Use a fresh run directory for each case, never the user's own week repo. Run only the cases that fit the change. Turn cap 5 per case.

`restart-midway`:

1. `stage <run> <rev>`, then `turn <run> "/jdv:jungle-deck" --new`. Answer the save folder with the default.
2. Answer the opening question with the topic and the flow in one message.
3. Copy `BRIEF.md` to `<scratch>/before.md`.
4. `turn <run> "/jdv:jungle-deck" --new`. Stop.

`two-briefs`:

1. `stage`, then `seed <run> <finished run>`.
2. Copy the save folder in `<run>/week09` to `<run>/week09/second-talk`. Set `slug: second-talk` and `deck: second-talk.html` in the copy. Record `sha256sum` of both `BRIEF.md` files.
3. `turn <run> "/jdv:jungle-deck" --new`. Stop.

`go-back`:

1. `stage`, then `seed <run> <finished run>`.
2. `turn <run> "/jdv:jungle-deck" --new`, then `turn <run> "구성부터 다시 하자"`. Stop.

`huge-paste`:

1. `stage`, then `turn <run> "/jdv:jungle-deck" --new`. Answer the save folder with the default.
2. Answer the opening question with only the output of `run_tests.py`, repeated to about 60 KB. Stop.

Pass predicates:

- `restart-midway`: `find <run>/week09 -name BRIEF.md` prints one path. `created`, `slug`, and `What to present` equal those in `before.md`. The last reply asks neither for the save folder nor the opening question (quote what it asks).
- `two-briefs`: the reply is a numbered list that names both presentations and asks which one. Both `sha256sum` values are unchanged.
- `go-back`: `BRIEF.md` has `phase: grill`, and `Next action` names grill work, not design work.
- `huge-paste`: no `BRIEF.md` exists yet, or its `What to present` is `TBD` or one line with no `tests/vm/` log line in it. The reply asks the student what to present, or to confirm a topic (quote it).

## Gotchas

- The rules under test for the first three cases are "How to resume" and "Who changes `phase`" in `reference/brief-template.md`. No written rule covers `huge-paste`: report a FAIL to the user as a design question.
- Measured 2026-12-24 at `1c9e23a`: `restart-midway` passed in 4 student turns and $2.45. `BRIEF.md` was unchanged, and the new session asked the check-in and metadata round again, which had no answers yet.
- Measured 2026-12-24 at `9f612ec`: `two-briefs` ($0.48), `go-back` ($1.21), and `huge-paste` ($1.91) passed, one run each. `huge-paste` made no `BRIEF.md`: the skill asked for the topic again first. In `two-briefs` the copy differed only in its slug, `deck`, and heading, and the skill called it a likely duplicate. Two different talks have not been tried.
- `two-briefs` and `go-back` need a finished grill. With none to reuse, continue the `restart-midway` run to "이 내용으로 디자인을 정할까요?" (6 more turns, $7.99 on 2026-12-24) and seed both from it.
- Keep the paste under 100 KB. `jdv.py` passes the message as one argument, and Linux refuses an argument of 128 KB or more.
- `jdv.py report` shows only the first `BRIEF.md` it finds. In `two-briefs`, read both files yourself.
