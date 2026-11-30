# Next session — <RUN>

<!-- The prompt a session ends with when its run is not done: after a preflight, which never
     starts its run; after a validation that recorded anything; after a run cut short; after a
     check refused in the session it would check. Given in the reply by default, and written to
     temp/handoff/<YYYY-MM-DD>-<run>.md only when the person asks for a file.

     It carries ids and commands that resolve in the plan set, and nothing else - no decision, no
     finding, no state the plan set does not hold. Where the next session needs something the
     plan set does not say, it is recorded there first and named here by its id. Deleting this
     file loses nothing. docs/ below means wherever the plan set lives. -->

Read `docs/10-PROGRESS-TRACKER.md` first: it says where every task below stands, and this prompt
does not.

Then run, in order:

```
<COMMAND>
<COMMAND>
```

<!-- One command a line, in the order they run:
       after a preflight                  /kf:preflight --validate <run>, then the run
       after a validation that recorded   /kf:preflight --validate <run>, in another fresh session
       after a clean validation           the run - /kf:chunk <run>
       after a run cut short              the run again; the conductor recomputes from the tracker
       after a check refused              the check, in a fresh session
     <run> is the run's argument as /kf:chunk takes it: --phase N, --flow <file> [<flow>], or ids. -->

**The run:** `<RUN>` — tasks <IDS>.

**Recorded for it:** <D-# and Q-# ids>, under the changelog entry headed
"<YYYY-MM-DD> — <Preflight | Validation> of `<RUN>`".

<!-- Delete the line above where nothing was recorded. Every id on it resolves in a register, and
     every task it settles a call for cites it in its Read: - so the next session finds it from the
     task, and this line only says where to look. -->
