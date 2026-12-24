---
id: agents-see-their-own-work-2026-12-23
type: artifact
status: evolving
version: 1.3
created: 2026-12-23
origin: synthesised
exposed: false
tags: [engineering, learning-loop, verification, autonomy]
linked_things:
  - id: autonomous-engineering-environment
    relation: documents
  - id: architecture-ratchet-learning-study-2026-12-22
    relation: derived-from
  - id: the-substrate-is-how-a-field-grows-its-own-compiler
    relation: references
  - id: the-learning-loop
    relation: references
    notes: "Its correction read found agents writing good checks and throwing them away, with nowhere to keep one. In engineering that place exists, and agents could not use it."
---

# Can an agent see its own work, and does the next one inherit what it saw?

A trial for [the engineering project](../things/plans/autonomous-engineering-environment.md)
on one product, run on the operator's machine with fictional data. Product
names, code and pictures stay with the product's owner.

## What we had missed

Two days of work had gone into handover, decisions and merge order. The
first constraint sat earlier. **Agents could not start the product, sign in
and look at a screen.** A finished feature had waited most of a day for the
operator to walk it through. When an agent was finally allowed to use
fictional accounts, it found three real faults the same day, then left the
tooling it had written in an ignored folder.

[pstack's setup guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/01-setup.md)
ranks this first. Of everything in it, the skill that lets an agent drive the
app "pays off the most". Its [overnight guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md)
makes the same tools a condition of leaving a loop alone.

A second gap appeared on the way. The product's unit tests could not all
pass on this machine. Git had rewritten line endings, and tests that compare
exact bytes failed for no real reason. Every agent met about twenty red
results it had to learn to ignore. One line in the repository's attributes
removed most of them. Eight remain. Six need an operating-system permission
and two are tests that assume Linux.

## What was tried

One command gives each checkout its own database, ports, fictional people
and virtual passkey, using the settings of the hosted tests. A page opens
signed in, and the browser tests the hosted run uses now run locally. It is
ready in about half a minute in development mode, or about a minute as the
finished build the hosted tests use.

| Question | Result |
|---|---|
| Does a check tell a broken version from a corrected one? | Yes. Same check, failed on the first and passed on the second. The author knew the faults. |
| Does an agent that does not know the faults find them? | Yes, once. Given only the requirement it found both in 14 minutes and 22 tool calls, plus others nobody had listed. |
| Do earlier agents' tests run here? | Yes. All 17 tried passed, including the longest journey, first time in 8 minutes on the finished build. |
| Can it raise a false alarm? | Yes, eight kinds, all from the environment. Five are fixed: a missing data step, a passkey's use counter, a badge taking keyboard focus, a half-written cache that answered "not found" for pages that exist, and a local address Linux could not find. Three belong to development mode: slow first pages, start-up code run twice, and once a crash in the compiler's own cache. Repeating on the finished build settles those, and a failed run in development mode now says so. |

## How a lesson reaches the next agent

One fault shows the whole path. A shared form cleared its error message when
a tick box was used.

1. In October it was fixed as an option, switched on for one form.
2. In December a new form lacked the option. The fault returned and was fixed
   the same way, and no test changed.
3. The fresh agent found it a third time, on the page beside the one just
   corrected. Seventeen checks had passed over it.
4. The form now recognises its own reset, so keeping the message no longer
   depends on the option. A browser test covers both pages, failed before the
   change and passes after it.

My first version of step 4 also put typed values back on every form. An older
test, written by an earlier agent for a different screen, refused it. That is
the return path working on its own author.

The first two fixes taught the next agent nothing, because an option has to
be remembered. The last one needs no memory. This is
[pstack's order](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md):
a mistake seen twice is removed by design where possible, then by a check,
with prose last.

So the return path has three parts, and none of them is a new store of
lessons.

- **The proof is a test in the product.** The tool that ran throwaway scripts
  was removed for that reason. The way to prove a change now leaves something
  the next agent can run, and every pull request will once it is merged.
- **A repeated mistake changes the code**, so there is nothing to remember.
- **The entry file says how to look** in a few lines, since that is the one
  thing an agent must know before it can use the rest.

## The next agent, once

A fresh agent got an ordinary request in the operator's style: say when an
invitation is already waiting, and never leave two live links. It was told to
read the product's entry file, which a real session would have loaded. Nothing
in the request mentioned tests, the running app or the trial.

It started the app, wrote its test, and ran it beside the kept one on the old
code. The kept test passed and its own failed. Then it changed the product,
looked at the screen at two sizes, and repeated everything on the finished
build. It took 18 minutes, 35 tool calls and 212,000 tokens, with no
correction from anyone.

The session that built these tools, and had not written the change, checked
it. The new test failed
on the old code and passed on the new. Two cases the author had not tried,
duplicates left from before the fix and a link open while it is withdrawn,
both held. In the second, the person is told why only because the form had
been repaired that morning. The first lesson was already helping the second job.

It also made a product decision nobody asked for, a button to replace a lost
link, and said so with its reason. That is the kind of choice the operator
still needs to see.

## The same thing on Linux

A cloud worker and a colleague's server both run Linux, so the trial was
repeated there from a fresh clone, on the operator's machine. The app started
and opened signed in after a database was supplied without administrator
rights. The finished build ran too. Two faults appeared that the first
machine had hidden. The stop command reported success while the server kept
running, because Linux showed the process under another name. One test could
not find a local address that the shared checks add to a system file as
administrator. Both are repaired in the tool, and stopping now checks that
nothing answers before it says so.

On the finished build all 8 browser tests tried passed, in each of three runs.
In development mode 7 passed and one failed, in both runs that finished
properly, because a saved draft was gone. The cause is now confirmed. Development mode runs the form's start-up
code twice. The second run finds the form already filled in from the draft and
throws the draft away. The finished build runs that code once and keeps it.
One other development run failed all 8, because the compiler's own cache had
crashed. The same tests then passed on the finished build.

The whole unit suite then ran there: 4,410 passed and none failed, including the
eight Windows cannot pass. Two more were skipped because they only apply to
Windows.

This was Linux on the operator's own machine. The next section is the hosted run.

## The same thing on a hosted cloud machine

The operator started a hosted cloud session on the first product
and gave it the same list. The tool did not work there unchanged. The database
would not start, because Ubuntu's own copy writes a file only its own user may
write. The browser tests could not find the browser that was already installed.
Opening a page also passed on a picture of the loading screen in 5 of 7 runs.
The agent found and repaired all three.

From a clean install it then took 12 seconds to start, 66 to start the finished
build, and 79 to run the whole unit suite, 4,410 passed and none failed. The
same 8 browser tests passed on the finished build. Everything it needed was
already installed, and it worked as an ordinary user because the session itself
is root. The first pass, repairs included, took about nine minutes. The repairs
were then tried on Windows, where the app started, opened signed in and stopped.

One session, one product. Nothing was interrupted, so recovery is untested.

## A second product, with pstack's generator

The first product's tool was built by hand. For the second, an agent was given
[pstack's generator](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md),
version 0.15.51, and told not to read the first one. The generator is a set of
instructions an agent follows. In 72 minutes the product had one command that
starts it from empty and twelve kept journeys through its real screens, with
no product code changed. A fresh agent, not told about any of this, found it
and used it to answer a question about access in 15 minutes.

The generator supplied the questions to ask of a repository, the shape of the
result, the list of features and the rules for proof. It left out three
things:

- **Running the code just changed.** The first deliberate break passed. The
  product was still answering with the old rule from memory. It now restarts
  when the code has changed.
- **Breaking a check on purpose.** The brief asked for that, the generator does
  not. Without it, the fault above would have gone unnoticed.
- **Trying it on an agent that has never seen it.** That agent found a case the
  author had not tested.

The agent that wrote the brief then checked the result from a clean copy. It
started in under two minutes and every journey passed. Two faults its builder
had not tried were planted: a sign-in that accepts any code, and a page that
says access was withdrawn when it was not. Both were caught, for the right
reason, and everything passed again once they were removed.

This was on Windows, against the development server and a throwaway database.
Uploading a document, real email and the finished build were not covered.

## Corrections made on the way

A first count said that half of recent screen fixes changed no test. That
counted commits. Counted by pull request, all 42 that changed a screen changed
a test, and 41 changed a browser test. The habit was sound. What was
missing was a way to run those tests before a pull request existed.

## Limits

Two products, two operating systems on one machine, one unprompted reviewer
and two later workers, all from the same model family. No agent was given the
same request without these tools, so the trial shows the path works and not
how much it adds. A virtual passkey says nothing about a real phone. Nothing
here has been merged or run by the hosted tests.

## Next

1. A second agent checks every change against the original request and attaches
   its proof, before the operator sees it.
2. Decide with the operator which kinds of change always need them. Migrations,
   sign-in, secrets and safety rules are the likely start.
3. Take the most repeated corrections in the history and give each the same
   treatment as the form above.
4. Then two jobs at once.
