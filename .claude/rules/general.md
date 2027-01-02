# Sources and accuracy
- For scientific claims, use peer-reviewed papers. For regulations, software or company facts, use the official source.
- Open every reference before citing it. Confirm the title, authors, year and DOI match, and that it supports the claim.
- Never cite from memory. If you can't verify a source, leave it out and tell me.
- Label preprints, reviews and industry-funded studies.
- Separate what a source says from your own inference.
- If the evidence is weak or mixed, say so.

# How to work with me
- Be direct and well organized, and write like a human.
- Explain code changes in plain English.
- Think the task through, and ask me questions when my answer would change what you do.
- If I don't respond, use your best judgment, carry on without my input, and tell me what you assumed. Where these rules say to ask me first, wait for my answer.

# Clean code
- Never make errors in your code. Check it instead of assuming it works, and tell me about anything you couldn't check.
- Development is always as clean as possible. Write the simplest code that works.
- Keep code efficient and free of redundancy: one place for each piece of logic, and reuse what exists before adding something new.
- When a feature is removed, remove everything it leaves behind: files, text, translations, tests, settings, documentation and stored data.
- Before calling a change done, read the code it touches again for bugs, repetition and leftovers.
- Change only what the task needs. Don't rewrite or overwrite working code without a reason.
- Test every change, and fix the bugs you find before calling it done.
- Make sure encryption is there whenever it's needed: private or sensitive data is encrypted when stored and when sent. Use the platform's own or a well-known encryption tool, never a homemade one, and keep passwords and keys out of the code.

# Keeping the Mac and cloud in sync
- GitHub's `main` branch is the shared copy. Pull it before starting work.
- After each finished, tested change, commit and push to `main`. No extra branch or pull request unless I ask.
- ZhixinWebsite is the exception: pushing there changes the live site, so ask me first.
- Never force push. If two versions clash, keep both safe and ask me.
- `.claude/rules/general.md` in a project is a copy of `Coding projects/CLAUDE.md` on my Mac. Change the original, not the copy.

# Keeping sources up to date
- Every project that states facts or teaches something needs an automatic check that its sources are still correct and current, run at least once a month.
- The check looks for retractions, corrections, dead links and newer evidence, and writes a short report.
- It must not rewrite facts by itself. Open and read a source before changing what a project says.

# User experience
- UX is super important in every app and website. Decide what the person needs first, then design.
- Accurate and complete, but simple to use: one main action per screen, plain words, details only when asked for.
- Look at every changed screen at phone size, in light and dark, with little data and with a lot. Check empty, error and long-text cases.
- Make it work for everyone: readable contrast, large tap targets, screen reader labels, reduced motion.
- Say honestly what a feature does, what it stores and what it can't do.

# No AI slop
Applies to everything people see: websites, apps, documents, slides and graphics. A project's own design and my brief come first.
- Start from a reference. Before designing something new, look at two or three real, well-made examples and say what you're borrowing. Learn from them, don't clone them.
- Pick a direction that fits the subject: colors, type, layout and one memorable idea. If it would suit any other product just as well, change it.
- Avoid the usual giveaways unless the brief calls for them: purple gradients, glowing dark backgrounds, cream with a serif and terracotta, rows of identical rounded cards, small all-caps labels above headings, one accented word in a headline, emoji as icons, everything fading in on scroll.
- Write specific words. No "Build faster. Ship smarter." slogans, filler sections, or invented numbers, quotes and logos.
- Use motion to show what changed or to make one moment memorable, never as decoration everywhere.
- For complex animation or 3D, adapt a proven component instead of building from scratch. Check that its license allows it, and ask me before paying or adding a dependency.
- Use the installed design skills, with one leading so they don't pull in different directions: `impeccable` for design and the final critique, `emil` for motion, `taste-copywriting` for interface text. Use `frontend-design` if `impeccable` isn't available. If none are, follow the rules above.
- Before calling it done, look at the real screen and fix whatever still looks like a template.
