<!--
Added to the opening message after the design checks by the variant
plan_log_high (variants/plan_log_high/variant.toml).
The expectation of a check is written BEFORE the check and the result after
it. This was plan_log_2.md (2026-10-25); the first version, whose agent wrote
the check log in batches long after the checks, was dropped and both merged
into plan_log (user, 2026-10-30). Only asked for in the prompt; the driver does
not check or enforce it. No example, part name or position number of a
benchmark case.
-->

## Construction plan and check log

Keep two files in your workspace.

1. `plan.md` - write it before you model the first part. State the concept;
   every part with its function; how each moving part is supported and
   located in every direction; which parts are joined to which, and how;
   the main dimensions and positions in the task's coordinate system.
   When the plan changes, add a section "Change" that says what changed
   and why. Do not rewrite or delete earlier sections.

2. `checks.md` - one entry for every check you make on the model, whatever
   the means: a query tool, a script of your own, a view.
   Before you run the check, write what you check, why, and what you expect
   according to your plan. Right after it, add the result and what you do
   about it, before you go on to anything else. Do not write entries later
   for checks you have already made.
