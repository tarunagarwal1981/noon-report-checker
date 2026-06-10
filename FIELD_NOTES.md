# Why I didn't let the small model do the math

*Field notes from building a noon-report sanity-checker for the Build Small Hackathon*

Every day at noon, every ship at sea writes a report. Position, distance run,
hours steamed, average speed, RPM, slip, fuel consumed, fuel remaining on board,
drafts, weather. It's the heartbeat of vessel performance — the data that feeds
fuel reconciliation, charter-party speed-and-consumption claims, emissions
reporting, and the quiet arithmetic that tells an office ashore whether a ship is
burning what it should.

And it is filled in by one tired officer, by hand, at the end of a watch.

So it has errors. Not malice — fatigue. A transposed digit in the fuel ROB. A
distance that doesn't match the speed because the log was read at the wrong
minute. A consumption figure carried over from yesterday. Individually trivial.
In aggregate, across a fleet and a month, they're the noise that buries the
signal everyone is trying to manage to.

For the Build Small Hackathon — small models (≤32B), real problems for someone
you know — I built a thing for exactly this: paste a noon report, and a small
model flags what looks wrong before it reaches the office. The "someone you know"
is a serving officer. The problem is one I've watched chew up analyst hours for
years.

## The temptation

The obvious build is: hand the whole report to the model and ask "what's wrong
with this?" Modern small models are fluent. Qwen2.5 will happily read a noon
report and tell you, confidently, that the fuel doesn't add up.

The trouble is the word *confidently*. Ask a 7B or 14B model to verify that
1,115.1 minus 27.5 equals 1,087.6 and you are rolling dice. Sometimes it's
right. Sometimes it says 1,089.6 with the same tone. For a tool whose entire job
is catching arithmetic errors, a checker that itself makes arithmetic errors is
worse than useless — it launders mistakes into trustworthy-looking output.

So the central design decision, the one everything else hangs off:

**The model never does arithmetic.**

## Two layers, two jobs

I split the work in two.

The **deterministic layer** is plain Python. It owns every number. Required
fields present? Values inside operational ranges? Does distance ÷ steaming hours
match the reported average speed? Does previous fuel ROB minus consumption plus
bunkers reconcile to the reported ROB? Is the slip consistent with engine
revolutions and propeller pitch? These are not judgment calls. They are facts,
computed instantly, the same way every time, with zero hallucination risk. When
this layer flags a fuel discrepancy, it's because the subtraction actually fails
— and it can show you the numbers.

The **model layer** does the two things a rules engine genuinely can't.

First, it *parses*. Real noon reports aren't tidy key-value pairs. They're terse,
abbreviated, idiosyncratic to each officer: `Stmg 23.8h, dist 291 obs, spd 12.2k,
me 98rpm slip 3.5`. A regex parser shatters on that. A small model reads it the
way a superintendent does, and hands clean structured fields to the deterministic
layer. This is where the "small model" is doing real, irreplaceable work.

Second, it offers *plausibility judgment* — the soft observations rules can't
make. Consumption that looks high for this speed and weather. A high speed
sustained in heavy seas. The kind of "hmm, that's odd" a human reviewer brings.
Crucially, it does this *after* the deterministic checks have run, and it's told
not to re-litigate the math. It adds colour; it never owns truth.

## The moment it clicked

I keep three test reports. One clean. One with a 10-tonne fuel ROB typo — a real,
boring, transposition error. One written in officer-shorthand.

The shorthand one is the demonstration. The regex fallback parser catches maybe
three fields out of it. The small model reads it cold, extracts every value
correctly, and the deterministic layer then confirms — in single-digit
milliseconds — that the numbers actually reconcile. Parsing I could never hand-
code, verification the model could never be trusted to do, each handled by the
layer suited to it. That division of labour is the whole product.

The typo report is the payoff: a calm green "all good" on the clean day, and a
single, specific, **CRITICAL** flag on the bad one — *prev 1,115.1 − cons 27.5 =
1,087.6, reported 1,097.6, drift +10.0 mt.* Not "the fuel seems off." The exact
discrepancy, with the working shown.

## What I'd tell the next person

A few things I'm taking away:

**Decide what the model is allowed to be wrong about.** Small models are
wonderful at language and unreliable at precision. Architect to that reality
instead of wishing it away. Give the model the fuzzy work and fence it out of the
exact work.

**Determinism is a feature, not a fallback.** The rules layer isn't the boring
part I built because I had to. It's the part that makes the output trustworthy
enough to act on. The model makes it usable; the rules make it credible.

**Small is genuinely deployable.** There's a version of this that runs entirely
offline on a 7B model — no cloud, no API. That matters more at sea than anywhere,
because connectivity on a ship is the actual constraint. A checker that needs the
internet is a checker that doesn't work where the report is written. "Small
model" stops being a hackathon limitation and becomes the deployment story.

The next step is the one that makes it real: a single anonymised report from the
ship, to tune the ranges to a specific vessel. Generic bounds catch the gross
errors. The vessel's true consumption band and propeller pitch catch the subtle
ones. That's the difference between a clever demo and a tool an officer would
actually keep open at noon.

Built small. On purpose.
