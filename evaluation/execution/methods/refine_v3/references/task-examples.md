# Task examples and completion criteria



**Rough:** "make the login page better"

**Refined:**
```
Goal: Fix the three usability problems on the login page reported in the last user test.

Why: Sign-in abandonment is the top drop-off in the funnel.

Context:
- src/pages/Login.tsx and src/components/AuthForm.tsx
- Problems from the test: no error message on wrong password, submit button disabled with no reason shown, password field has no show/hide toggle
- Project uses Tailwind and react-hook-form

Done when:
- Wrong password shows an inline error under the field
- Submit button is enabled, and validation errors appear on submit
- Password field has a show/hide toggle
- Existing tests in src/pages/__tests__/Login.test.tsx still pass

Out of scope:
- Visual redesign, OAuth providers, the signup page

Assumptions (correct me if wrong):
- "Better" means the user-test findings, not a visual refresh
- The three problems above are the ones you meant

Open questions: none
```

**Rough:** "add a flag to the script to skip the download step"

**Refined:** "Already specific. Running it." (Then do it. One step, named target, clear finish.)

**Rough:** "clean up this repo and also set up CI and write docs"

**Refined:** Split into three prompts and tell the user why: three unrelated tasks in one prompt each get a third of the attention. Refine the first, list the other two as follow-ups.

**Rough (mid-task):** "/refine quick fixes: zoom out a bit more at the start, the model is cut at second 4, and let the surface appear while rotating"

**Refined:** `Running: edit the current animation script (new versioned copy) for a wider opening zoom so nothing is clipped at 4 s, and fade the surface in during the rotation. Done when a low-res test render shows both.` Then do it. No template.


## Completion criteria by task


The template was born on coding tasks, but the hard part is the same everywhere: a finish line someone could check. When the task is not code, these are the usual shapes:

| Task | Observable finish line |
|---|---|
| Writing (paper section, email, doc) | Named sections exist; word or page limit met; every claim that needs a source has one; a stated reader could act on it |
| Research or literature | N sources found from named databases, each with link and one-line relevance; a stated question answered yes/no/unclear with evidence |
| Data analysis | Named output file or table exists; a number is computed and checked against a sanity value; plots have labeled axes and units |
| Figure or slide | Size and format (e.g. 16:9 PNG at 300 dpi); the one message it must show; consistent colors with a named reference figure |
| Decision or recommendation | Options listed with the criteria from the prompt; one recommendation; what would change it |
| Learning a topic | The questions the user should be able to answer afterwards, or a quiz they pass |
| Long or remote job | See the delegation template below |

The user often writes the why and a deadline into the rough prompt ("the why is...", "deadline 2 hours", "when is today"). Those map to Why and Budget; never drop them. Budget drives scope: with a 2-hour box, say up front which parts of Done-when are in and which become follow-ups.

