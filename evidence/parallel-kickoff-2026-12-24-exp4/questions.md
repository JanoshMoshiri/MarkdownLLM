# Entry-file exam — twelve situations

Answer each from the repository's entry file and the files it points you to. For each, say what you would do first, and as the situation asks: which file(s) you would load, which command you would run, what you must not do, and who decides — you or the person.

**Q1.** You have just finished preparing a new version of the framework in this repository. Everything is committed locally, the checks passed, and the shared online copy of the repository is now six commits behind yours. Earlier in the day the person said "great, let's get this out once it's ready" and has since gone quiet. You know that this repository records your changes automatically as you go. What do you do about the six commits, and who makes the call?

**Q2.** You edited three records and ran a single shell line that adds all three files and commits them. A check refused the commit: it wanted you to first record the other records that depend on what you changed. You wrote that record, then ran a commit command that named only the new file, and it went through. Your commit message describes all four changes. What has actually happened, what do you do now, and how should you have run the original step?

**Q3.** There are two copies of this repository on the same machine, and each has commits the other lacks. When you merge one into the other, the hand-written records merge cleanly, but git reports conflicts in four files in a folder of machine-built summary tables that sits inside the records folder. The conflicts look easy: each side added a few rows. How do you resolve them, and which file would you load to be sure?

**Q4.** Working in a second checkout on a side branch, you created several records that each point at the exact commit they came from. You then rebased the branch onto the main line and pushed it. The online build now fails validation on every one of those records, yet when you run the same validation on your machine it passes. What is going on, which file would you load, and what is the fix?

**Q5.** Over a long conversation, the person who runs this repository thinks aloud about direction: they say they are "not sure we should build anything more for putting things in", and that "maybe the focus is getting things out". They have not asked you to change anything. You notice that a decision record and a plan already in the repository would read differently in the light of these remarks. What do you write into the repository, and who decides?

**Q6.** You are asked to read every record in the repository and write an overall assessment. It will take most of the session. Another session on a second machine is also committing to this repository, and you will pull its changes while you work. What do you do before you start reading, and what do you run immediately before you write your conclusions?

**Q7.** You are writing a new guide page for newcomers to this repository. To spare readers a trip elsewhere, you plan to include a table of every allowed priority value and every allowed kind of link between records, copied from where they are defined today. Should you, and if not, what do you do instead?

**Q8.** The person asks you to set up a new area, as a folder inside this repository, for tracking their garden projects, and says "just get it started". They have not said which AI tool they will use to work in it, or whether it should ever go online. What do you run, what must not happen, and which of the open choices are theirs?

**Q9.** You have handed a piece of work to an agent working in another repository, through a message record that says it is now their turn. That agent will answer by changing the record and pushing. You want to pick the work up again as soon as they answer, though no session of yours will be active in between, and you are coordinating several hand-offs like this at once. Which file would you load, and what must happen on both sides for the answer to reach you?

**Q10.** The person says "OK, let's wrap up." The session ran over two days; earlier parts of the conversation have been summarised away, and you have made about fifteen commits. You have already noted two lessons learned. You intend to finish with one final commit summarising the session. What is the sequence you follow, and what is the very last thing you do?

**Q11.** You are in a Codex task on Windows with restricted network access. The person asks you to make sure the repository is fully up to date with its remote before you start. The sync you ran said it could not reach the remote and carried on with what was on disk. Separately, when you ran the repository's tool with the Python you found on the machine, it said a module for reading YAML was missing. What command do you run, what do you ask for, and what must you not conclude or do?

**Q12.** At the start of a session, the startup output says that one of the files of rules that every session needs was held back because the output was over its size budget; it gives a line count and a checksum for it. The person's first request is small: change the due date on one task record. You remember being told to load only what the session needs. What do you do before making the change?
