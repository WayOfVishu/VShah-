# PRD: Afterglow

**Status:** Draft, 2027-01-01
**Source:** [FEATURES.md](FEATURES.md). Where the two documents differ, this PRD wins.

## 1. Introduction

Afterglow is a web app for New Year's resolutions. The user types one sentence, such as "read 40 books in 2027". The app turns it into a plan with milestones and one small step for the current week. The user checks in once a week.

Most trackers stop being useful when the user falls behind. Afterglow treats that moment as the main feature: it welcomes the user back and offers a new plan.

Everything in the app supports one loop:

1. **Wish:** turn a sentence into a goal with a number and a deadline.
2. **Step:** show one thing to do this week.
3. **Check-in:** record progress in about ten seconds.
4. **Comeback:** offer a new plan when life differs from the old one.

Version 1 has one user. The app runs on a cloud host and opens in the browser of any phone or computer, behind one password.

### Terms

| Term | Meaning |
|---|---|
| Resolution | One goal the user is tracking |
| Count goal | A resolution with a number to reach, such as 40 books |
| Week | Monday to Sunday, in the user's time zone, which is a setting of the app |
| Check-in | A progress entry for a week. An entry of 0 is a check-in |
| Missed week | A full week that has ended with no check-in dated in it. Weeks that began before the goal was created in the app, or before its latest replan, never count |
| Pace | Planned progress per day |
| Next unit | The first unit not yet done. At 6 of 40 books, it is book 7 |
| Overdue | The due date of the next unit has passed |
| Comeback | The screen that helps the user replan |

## 2. Goals

1. Let the user save a count goal in under one minute.
2. Let the user check in with at most three taps from the home screen.
3. Offer help when the next unit is two weeks overdue or the user has been silent for two weeks, and never push a new plan on someone who is on schedule.
4. Have a real resolution tracked in the app by January 10, 2027.
5. Keep the core loop fully usable without AI.

## 3. Release Plan

Each phase is a separate release. Finish, test and use one phase before starting the next.

| Phase | Release | Contents | Requirements |
|---|---|---|---|
| 1a, by January 10 | First usable version | Create a count goal, This Week, check-in, cloud hosting with a password | 1, 4, 6, 8, 13, 15 to 19, 27, 29, 30 |
| 1b, by January 17 | Comeback | Reason, Comeback, weekly calendar event | 5, 20 to 26, 33 to 35 |
| 2 | Complete core | Sentence parsing, milestones, focus, goal completion, export and delete | 2, 3, 7, 9 to 12, 14, 28, 31, 32 |
| 3 | Gap Filler | Book list and Gemini book suggestions | 36 to 47 |
| 4 | Other goal types | Habit, project and quit goals | 48 to 53 |
| 5 | Spirit | Year Map, Spark the mascot, celebrations, fresh starts, letter to December | 54 to 60 |

There is no AI before phase 3. In phase 1a, the user fills in the goal form by hand. Until requirement 31 ships, back up the data with `pg_dump`.

The calendar event ships with the Comeback because the Comeback appears only inside the app. Without a reminder, it cannot reach someone who has stopped opening the app.

## 4. User Stories

**Phase 1**
- As a user, I want to type my resolution as a sentence so that starting feels easy.
- As a user, I want to see one step for this week so that a yearly goal does not overwhelm me.
- As a user, I want to check in from my phone anywhere so that I do not have to sit at a computer.
- As a user who has fallen behind, I want to choose a new plan so that I continue instead of quitting.
- As a user who read but forgot to log, I want to add what I missed before I am offered a smaller goal.
- As a user, I want a weekly calendar reminder so that I remember to check in.

**Later phases**
- As a user with 12 books in mind for a goal of 40, I want suggestions that suit my list so that I can fill the gap. (Phase 3)
- As a user, I want to track habits, projects and things I am quitting so that all my resolutions live in one place. (Phase 4)
- As a user, I want progress to feel festive so that I enjoy coming back. (Phase 5)

## 5. Functional Requirements

### Core loop (phases 1a, 1b and 2)

The table in section 3 shows which phase each requirement belongs to.

**Create a resolution**

1. The system must show a text box labelled "In 2027, I will…". The year must come from the current date.
2. The system must fill in an editable form from the sentence using ordinary code, not AI. It uses the first number that is not the current year as the target, and the word after it as the unit. The deadline defaults to December 31 of the current year.
3. If the system cannot find a number or unit, it must leave that field empty for the user to fill in.
4. The system must let the user edit the title, target, unit and deadline before saving.
5. The system must ask "Why does this matter to you?" The answer is optional.
6. The system must reject a target that is not a whole number of 1 or more, and a deadline before today. The message must say how to fix the problem.
7. The system must show a gentle warning when the user creates a fourth active resolution. The user can still continue.
8. The plan must have a start date that the user can edit. It defaults to today and can go back to January 1 of the current year, so progress made before the goal was added can be logged. The start date cannot be in the future or after the deadline.

**Milestones**

9. The system must create milestones at 25%, 50%, 75% and 100% of the target. It rounds each value up and removes duplicates. A target of 40 gives 10, 20, 30 and 40.
10. Each milestone must have a due date, calculated with the due date formula in section 6.
11. The user must be able to rename a milestone and add an optional reward.
12. The system must mark a milestone complete when total progress reaches its value. If a check-in is edited and progress drops below the value, the milestone becomes incomplete again.

**This Week (home screen)**

13. The system must show one next step per active resolution, with its due date and current progress. Example for a plan that started on January 1: "Read 40 books: finish book 7 by March 5. You're at 6 of 40."
14. The user must be able to mark one resolution as this week's focus. Other resolutions stay visible but less prominent.

**Check-in**

15. The user must be able to add 1 to a count goal with a single button on the home screen.
16. The user must be able to enter another whole number, including 0, and an optional one-line note. A button labelled "Nothing this week, still here" must save a 0, so the user knows that it counts as a check-in.
17. The system must allow several check-ins in the same week and add them together.
18. The user must be able to undo, edit or delete a check-in.
19. The user must be able to date a check-in on any day from the original start date to today.

**Comeback**

20. The system must offer a Comeback for an active goal when either condition is true:
    - **Overdue:** the next unit is 14 or more days past its due date.
    - **Silent:** the last two full weeks were both missed, and there is no check-in this week either.

    The user must also be able to open the Comeback from the resolution page at any time.
21. The Comeback must open with a welcome message and the user's own reason, if they gave one. It must then ask, "Anything you haven't logged?"
    - If the user adds check-ins, the system must recalculate before going on.
    - If the user has nothing to add and has not checked in this week, the system must save a 0 for this week.
    - The system must then show the replan choices only if the next unit is overdue or the user opened the Comeback themselves. Otherwise it must say the plan is on track and close.
22. The Comeback must offer these choices, each showing its resulting numbers before the user confirms:
    - **Pick up the pace:** keep the target and calculate a new pace for the days left.
    - **Right-size it:** choose a lower target. Show up to two: one based on the original pace, and one based on the user's actual pace so far.
    - **Change or retire it:** edit the goal, or close it with credit for what was done.
23. The system must hide a right-sized target that is not lower than the current target, or is not higher than current progress. If both targets are the same, it must show one. If none is left, it must hide "Right-size it".
24. The user must be able to choose "Not now". The system then does not offer the Comeback for that goal for 14 days. Leaving the replan choices without picking one counts as "Not now".
25. After a replan:
    - The system must start a new plan on the replan date and calculate new due dates from it.
    - Weeks that began before the replan must no longer count as missed, so the Comeback does not return straight away.
    - Progress at the start of the new plan is the sum of all check-ins dated on or before the replan date. If the user later adds, edits or deletes one of those check-ins, the system must recalculate it. The chosen target does not change.
    - Completed milestones stay. Unfinished milestones are recalculated from the new target, leaving out values already reached.
26. The system must save every plan change with its date, old target, new target and the choice made. The resolution page must show this history.
27. The system must never show "failed" or "streak lost", and must never reset progress to zero.
28. When a goal reaches its target, the system must mark it complete. When a deadline passes before that, the system must offer to close the goal with credit or set a new deadline.

**Access and data**

29. The user must be able to open the app over HTTPS from any phone or computer, without a computer at home being on. Everything except the login screen must need the password. A device stays logged in, and changing the password logs out every device.
30. Every screen must work at a width of 360 pixels without sideways scrolling.
31. The user must be able to export all data as JSON.
32. The user must be able to delete one resolution or all data. The system must ask for confirmation first.

### Weekly nudge (phase 1b)

33. The system must let the user download an `.ics` file with one weekly repeating event. The default is Sunday at 7 pm, and the user can change the day and time.
34. The event must be titled "Afterglow check-in". It must not name any resolution, because calendars are often shared.
35. The event must import correctly into Google Calendar, Apple Calendar and Outlook.

### Phase 3: Gap Filler (books only)

36. The user must be able to add, edit and remove books by hand on a count goal that tracks books.
37. The system must show the gap, such as "12 chosen, 28 to go".
38. The user must be able to check in by marking a listed book as finished. This adds 1 to progress.
39. When the user presses "Suggest 5 more", the system must ask Gemini for five books based on the user's list and preferences.
40. Each suggestion must show a title, an author and a one-line reason.
41. The system must find each suggested title and author in Open Library before showing it, and drop any book it cannot find. It must show fewer than five books rather than invent more.
42. The user must be able to answer "Add", "Not for me" or "Already read". The system must not suggest listed, rejected or already-read books again.
43. Before the first request, the system must show what will be sent to Gemini and ask for consent.
44. The system must send only book titles, authors and reading preferences. It must never send the user's reason or notes.
45. Each resolution must have a "Keep private" switch that blocks all AI requests for it.
46. AI must run only when the user presses a button. Results must be saved, so reopening a page makes no new request.
47. If Gemini or Open Library is unavailable, the system must say so, keep everything the user entered and offer manual entry.

### Phase 4: Other goal types

48. The system must support three more goal types:

| Type | Example | Milestones | Weekly check-in | Offer a Comeback when |
|---|---|---|---|---|
| Habit | Gym 3 times a week | 4, 12, 26 and 52 good weeks, where they fit before the deadline | Times done this week | Two full weeks in a row are missed or below half the weekly target |
| Project | Launch a blog | Ordered steps with dates | Tick finished steps | A step is 14 or more days overdue, or the user is silent while an unfinished step is due |
| Quit | Stop late-night scrolling | 7, 30 and 90 good days in total | Good days this week, 0 to 7 | Two full weeks in a row are missed or below half the weekly target |

- The user must set a weekly target when creating a habit goal (times per week) or a quit goal (good days per week, 1 to 7).
- "Silent" has the same meaning as in requirement 20. Weeks that began before the goal was created or last replanned never count, for any type.
- Requirements 21, 24 and 26 apply to every type. For habit and quit goals, a week below half the weekly target takes the place of an overdue unit in requirement 21.
49. Comeback choices must suit the type. Every type also offers "Change or retire it".
    - **Habit:** make it easier, such as 10 minutes instead of an hour, or lower the frequency.
    - **Project:** move dates or drop steps.
    - **Quit:** keep the target and try a different approach. This choice comes first. A lower weekly target may come second, but never for goals about alcohol or drugs. Total good days are always kept.
50. The system may use Gemini to draft 4 to 8 project steps, or to suggest concrete versions of a vague wish. The user must approve the result before it is saved. Requirements 43 and 45 to 47 also apply here.
51. Before sending a wish or project title to Gemini, the system must show the exact text and let the user cancel.
52. Goals about health, weight, alcohol, drugs, money or relationships must be private by default and must not use AI-written plans.
53. The system must not set calorie, weight-loss or medication targets. For goals about stopping alcohol or medicine, it must say that stopping suddenly can be dangerous and recommend medical advice first.

### Phase 5: Spirit

54. The system must show a Year Map: a 12-month night sky where each milestone is a firework that lights up when reached. Comebacks have their own colour.
55. The Year Map must also be available as a plain list. Colour must not be the only sign that a milestone is complete.
56. The system must show short, hand-written lines from Spark, the mascot. Spark jokes about the situation, never about the user, and can be muted.
57. The system must celebrate creating a resolution, checking in, reaching a milestone and finishing a goal. Bigger moments get bigger effects.
58. The system must switch off animation when the device asks for reduced motion.
59. The user must be able to write a letter to their future self. It stays sealed until December 31.
60. On the first of each month, the system must offer a short look back and a chance to adjust the plan.

## 6. Calculation Rules

All numbers come from code, never from AI. Count both the start day and the deadline as plan days.

| Value | Formula |
|---|---|
| Original pace | target ÷ total days in the first plan |
| Actual pace | current progress ÷ full days since the original start date. Not available on the start date |
| Starting progress | 0 for the first plan. After a replan, the sum of check-ins dated on or before the replan date |
| Current pace | (target − starting progress) ÷ days in the current plan |
| Due date of unit *n* | current plan's start date + ((*n* − starting progress) ÷ current pace, rounded up) − 1 day |
| Days overdue | today − due date of the next unit. The next unit is overdue when this is 1 or more |
| Right-sized target | current progress + (original pace or actual pace × days left, including today), rounded down |

Calculate with whole numbers or exact fractions, not floating-point numbers, so that the last unit is always due on the deadline.

If the user edits the target or deadline directly, the edited plan becomes the new original pace.

**Worked example, to be used as a test.** The goal is 40 books from January 1 to December 31, 2027, which is 365 days. On March 1 the user has read 3 books.

- Days left, including March 1: 306.
- Next unit: book 4, due on February 6. It is 23 days overdue, so the Comeback appears.
- Pick up the pace: 37 books in 306 days, or about one every 8 days.
- Right-size it, original pace: 3 + (40 ÷ 365 × 306) = 36.5, rounded down to 36 books.
- Right-size it, actual pace: 3 + (3 ÷ 59 × 306) = 18.6, rounded down to 18 books.

**More cases to test.** All plans run from January 1 to December 31, 2027, and the goal was created on January 1 unless stated.

| Case | Expected result |
|---|---|
| Targets of 4, 12, 24, 40, 52 and 100, with every unit finished on its due date | Replan choices are never offered |
| 40 books, nothing logged | The Comeback appears on Monday, January 18, with replan choices |
| 12 books, nothing logged | The Comeback appears on January 18 and asks for missing entries. It offers no replan, because book 1 is not due until January 31 |
| 40 books, goal created on January 10 with a start date of January 1, nothing logged | The Comeback appears on January 24, because book 1 was due on January 10 |
| The user returns on a Wednesday after two missed weeks, logs a book and replans | The Comeback does not appear again that week |
| The user replans, then adds a book dated before the replan | Starting progress rises by 1 and the target stays the same |

## 7. Non-Goals

These are out of scope for version 1. Reconsider them only if the app is still in use in March 2027.

- Accounts for more than one person
- Sharing plans with other people
- A local AI model
- "Year Wrapped", a shareable December recap
- Suggestions for films, recipes or hikes

These are not planned at all:

- A block editor, a full calendar or an open-ended chatbot
- Leaderboards, or streaks that reset to zero

## 8. Design Considerations

| Screen | Purpose | Phase |
|---|---|---|
| This Week | Next steps and check-ins (home) | 1a |
| New resolution | A plain form at first. From phase 2, one sentence in and an editable plan out | 1a |
| Resolution page | Check-ins and plan history. Milestones from phase 2, book list from phase 3 | 1b |
| Comeback | Log what was missed, then replan if needed | 1b |
| Settings | Weekly reminder. Later: export, delete, AI consent and Spark | 1b |
| Year Map | The whole year at a glance | 5 |

- Design for the phone first, because the check-in is the most frequent action.
- Use a warm, encouraging tone. Do not use red to show that a goal is behind.
- Every action must work with a keyboard, and every input must have a label.

## 9. Technical Considerations

**Stack:** Python with Flask, a REST API that exchanges JSON, PostgreSQL, and plain JavaScript. No frontend build tool is needed. Vercel runs the Flask app and serves the HTML, CSS and JavaScript files. Neon hosts PostgreSQL.

**Database.** PostgreSQL holds everything. From phase 3, saved Gemini responses and cached Open Library results go in one table with a `JSONB` column. A second database such as MongoDB is not needed for one user.

| Table | Main fields | Phase |
|---|---|---|
| `resolutions` | title, type, target, unit, start date, deadline, reason, status, focus, created date, Comeback hidden until | 1a |
| `checkins` | resolution, date, amount, note | 1a |
| `plan_changes` | resolution, date, old and new target, old and new deadline, progress at the time, choice | 1b |
| `milestones` | resolution, name, target value, due date, reward, completion date | 2 |
| `saved_results` | source (Gemini or Open Library), request, response (`JSONB`), date saved | 3 |

`plan_changes` keeps the progress shown to the user as history. Calculations use starting progress from section 6, which can change when late entries are added.

**Hosting**

- Use the free plans of Vercel and Neon. Neon's database sleeps after five idle minutes, so the first page after a break takes a moment longer.
- The password must have at least 16 characters, because login attempts are not counted. Keep it, and the database address, in Vercel's environment variables.
- Keep the login in a signed cookie that scripts cannot read and that is sent only over HTTPS and only from the app's own pages.
- Accept only the app's own address in the `Host` header, accept changes only as JSON, and do not enable cross-origin requests. This stops other websites from changing data.
- Cloud servers run on UTC. Calculate "today" from the time zone setting, never from the server's clock alone.
- Run Flask with debug mode off.
- Vercel and Neon store or process everything the user enters, including notes and reasons. Review this before phase 4 adds sensitive goals.

**Other notes**

- Check all input on the server, even when the browser has checked it already. Display user text as text, never as HTML.
- Keep the Gemini API key and database password in an environment file that Git ignores. The key must never reach the browser.
- Ask Gemini for JSON that follows a fixed schema, and validate it on the server.
- Cache Open Library responses and identify the app in the `User-Agent` header, as its API guidelines ask.
- Put the calculation rules in functions that do not touch the database, and test them with the cases in section 6.

## 10. Success Metrics

| Question | Target |
|---|---|
| Is it usable in time to matter? | A real resolution is tracked by January 10, 2027 |
| Does it survive February? | Check-ins are logged for at least 6 of the 8 weeks from January 11 to March 7 |
| Does the Comeback work? | After a missed week, the user logs again within two weeks |
| Are the suggestions useful? | At least 2 of every 5 suggested books are added |
| Are the suggestions real? | Every suggested book is found in Open Library |

If check-ins have stopped by March, fix the core loop before adding anything else.

## 11. Open Questions

1. Is the name Afterglow available? This matters only if the app becomes public.
2. When will the letter to December be written? It ships in phase 5, so it will not be available on January 1.

### Decided on 2027-01-01

- **MongoDB:** dropped. PostgreSQL covers both jobs.
- **Hosting:** the app does not run on the user's own computer. It runs on Vercel, with the database on Neon. This replaces the earlier plan of home Wi-Fi access followed by Tailscale.
- **Password:** required, because the app is now on the public internet. This replaces the earlier decision not to have a PIN.
- **Comeback rules for habit, project and quit goals:** set in requirements 48 and 49.
