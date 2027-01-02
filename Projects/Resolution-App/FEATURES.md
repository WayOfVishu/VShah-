# Afterglow: feature description

*Working title. Afterglow is what remains once the fireworks stop.*

**Status:** Draft, 2027-01-01. No code yet.

## 1. Summary

Afterglow is a web app for New Year's resolutions. You type one sentence, such as "read 40 books in 2027", and it becomes a plan for the year with milestones and one small step for this week. You check in once a week. When you fall behind, the app redraws the plan instead of scolding you.

Most trackers are built for people who are succeeding. Afterglow is built around the week you miss.

### The loop

1. **Wish:** turn a sentence into a goal with a number, a deadline and a reason.
2. **Step:** show one thing to do this week.
3. **Check-in:** record progress in about ten seconds.
4. **Comeback:** when life differs from the plan, offer a new plan.

A feature belongs in version 1 only if it makes this loop work.

### What we borrow from other apps

| Inspiration | What Afterglow takes | What it leaves out |
|---|---|---|
| Notion | One page per resolution, with a list and free-text notes | Block editor, databases, nested pages |
| Calendar | A 12-month view of milestones | Event scheduling, calendar sync |
| Reminders | One weekly nudge that arrives outside the app | Many alerts per day |

### Assumptions to confirm

- The first user is the developer. The app runs on a cloud host, not on the developer's machine.
- There is no revenue goal.
- Version 1 is in English, with one user, one password and no accounts.

## 2. Resolution types

Different resolutions need different plans and different ways to recover. Every resolution has one type.

| Type | Example | Milestones | Weekly check-in | When you fall behind |
|---|---|---|---|---|
| **Count** | Read 40 books | Running totals: 10, 20, 30, 40 | "How many did you finish?" | New pace or smaller target |
| **Habit** | Gym 3 times a week | 4, 12, 26 and 52 good weeks | "How many times this week?" | Lower the frequency, then rebuild |
| **Project** | Launch a blog | Ordered steps with dates | "Which steps are done?" | Move dates or drop steps |
| **Quit** | Stop late-night scrolling | 1 week, 1 month, 3 months in total | "How many days went to plan?" | Keep the total and never reset to zero |

Vague wishes are turned into one of these types. "Be less stressed" might become the habit "take a 20-minute walk, 3 times a week". The user always makes the final choice.

## 3. Version 1 features

### 3.1 Make a resolution

The first screen has one text box: **"In 2027, I will…"**

1. The user types a sentence.
2. The app fills in an editable card: type, target, unit and deadline.
3. The app asks, **"Why does this matter to you?"** The answer is optional and comes back during a Comeback.
4. The user confirms, and a small firework goes off.

For count goals, the app also asks what the user wants from it. Forty books for fun and forty books to learn history need different lists, and sometimes a different number.

**Done when:**
- A count goal can go from sentence to saved plan in under a minute.
- Every field can be edited, and the form works with AI switched off.
- A target of zero, a negative target or a past deadline is rejected with a clear message.
- Creating a fourth active resolution shows a gentle warning that fewer goals are easier to keep. It does not block the user.

### 3.2 Milestones

The app breaks the year into small wins.

- **Count and habit goals** use arithmetic, not AI. Forty books becomes 10 per quarter, or about one every nine days.
- **Project goals** can use AI to draft 4 to 8 steps. The user edits, reorders or deletes them before saving.
- The user can rename a milestone and attach a reward, such as "20 books: buy the nice edition".

**Done when:**
- Count milestones always add up to the target.
- A resolution started mid-year is planned only across the time left.
- No AI-written milestone is saved without the user's approval.

### 3.3 This Week

This is the home screen. It shows one next step per active resolution and nothing else competing for attention.

> **Read 40 books:** finish *The Left Hand of Darkness*. You're at 6 of 40.
> **Gym 3 times a week:** two down, one to go.

With several resolutions, the user can mark one as **this week's focus**. The others stay visible but quieter.

### 3.4 Ten-second check-in

- Count: tap **+1**, or pick the finished item from the list.
- Habit and quit: choose a number from 0 to 7.
- Project: tick a step.
- An optional one-line note is saved to the resolution's page.

**Done when:**
- A check-in takes no more than three taps from the home screen.
- A mistaken check-in can be undone or edited.
- A missed week can be filled in later.

### 3.5 The Comeback

This is the signature feature. It appears when a goal is clearly behind its plan, or when the user returns after two or more missed weeks.

It opens with a welcome, not a number in red. It then shows the user's own reason and offers three choices:

1. **Pick up the pace:** keep the target and recalculate.
2. **Right-size it:** keep the original pace and accept a smaller target.
3. **Change or retire it:** edit the goal, or close it with credit for what was done.

**Worked example.** The user reads 3 books in January and none in February. On March 1, 306 days are left.

> "Welcome back! February gets everybody. You have 3 books and a whole spring ahead. Want to read one about every 8 days and still reach 40? Or keep your original pace and aim for 36?"

**Done when:**
- All numbers come from code, not from AI.
- No screen says "failed" or "streak lost", and progress never resets to zero.
- The old plan is kept in the history, so the user can see how the goal changed.
- Retiring a goal is as easy as continuing it.

### 3.6 The Gap Filler

Many resolutions begin with a partial list: 12 books in mind for a goal of 40, 5 recipes out of 50, or 3 hikes out of 12. The Gap Filler helps complete the list. Version 1 supports **books only**.

1. The user adds the books they already have in mind.
2. The app shows the gap: "12 chosen, 28 to go."
3. The user presses **Suggest 5 more**.
4. Each suggestion has a title, an author and a one-line reason linked to the user's list.
5. The user picks **Add**, **Not for me** or **Already read**. Those answers shape the next batch.

Suggestions come five at a time because 28 at once is a chore. The user can stop whenever they like, since a good list for the next two months is enough.

**Done when:**
- Every suggested book is matched by title and author in Open Library before it is shown. Unmatched books are dropped.
- Books that are already listed, rejected or read are not suggested again.
- If fewer than five survive the check, the app shows fewer instead of inventing more.
- Books can always be added by hand.

### 3.7 The Year Map

One playful screen shows the year as a 12-month path through the night sky. Each milestone is an unlit firework that lights up when reached. Comebacks get their own colour, so returning looks like an achievement.

**Done when:**
- The map also works as a plain list for keyboard and screen-reader users.
- Animation is switched off when the device asks for reduced motion.
- Colour is never the only sign that a milestone is complete.

### 3.8 The weekly nudge

A closed website cannot remind anyone by itself. Version 1 therefore offers a small `.ics` file that adds one repeating event to the user's own calendar: **"Afterglow check-in, Sunday 7 pm."**

The event contains no milestone dates. An exported file is a snapshot, so dates inside it would become wrong after the first Comeback. A general weekly event stays correct all year.

**Done when:**
- The user can choose the day and time.
- The event imports correctly into Google Calendar, Apple Calendar and Outlook.
- The event does not reveal the resolution, because calendars are often shared.

### 3.9 New Year's spirit and personality

- **Spark**, a small leftover firework that refuses to go out, is the app's voice. Spark is cheeky about the situation and never about the user.
- **A letter to December:** on day one, the user can write a note to their future self. It stays sealed until December 31.
- **Fresh starts:** the first of each month offers a short look back and a chance to adjust the plan.
- **Celebrations** grow with the milestone. A check-in gets a flicker, and a finished resolution gets the full show.

| Moment | Spark says |
|---|---|
| First check-in | "And we're off. Most resolutions don't get this far. I checked. (I didn't check.)" |
| Quiet week | "Zero is a number. Logging it counts as showing up." |
| After a long break | "You're back! I kept the lights on." |
| Goal made smaller | "36 is still a ridiculous number of books. I love it." |

Spark's lines are written by hand and stored in the app, which makes them instant, free and safe. Spark can be muted.

## 4. How the AI works

### Cloud or local

"Gemini API" and "local LLM" are two different things. Gemini runs on Google's servers. A local model, such as Gemma running through Ollama, runs on your own computer.

**Version 1 uses the Gemini API.** It needs no large download and suits an app that makes only a few requests. A local model is the planned next step if private goals need AI help.

### What AI does and does not do

| AI does | Ordinary code does |
|---|---|
| Suggest books similar to the user's list | Check that those books exist |
| Draft steps for project goals | Calculate pace, dates and progress |
| Suggest concrete versions of a vague wish | Decide when to offer a Comeback |

### Rules

- **Only on request.** AI runs when the user presses a button, never in the background.
- **Structured answers.** Gemini is asked for JSON that follows a fixed schema, and the server validates it before use.
- **Saved results.** Suggestions are stored, so reopening a page makes no new request.
- **Graceful failure.** If Gemini is slow, rate-limited or unavailable, the app says so and offers the manual route. Nothing the user typed is lost.
- **Protected key.** The API key stays on the server and never reaches the browser or the repository.

### Privacy

Google's terms say not to submit sensitive, confidential or personal information to the unpaid Gemini service. They also say that content may be used to improve Google's products and may be read by human reviewers. For this reason:

- Before the first request, the app shows exactly what will be sent and asks for consent.
- Book requests contain only book titles, authors and reading preferences. They never include the user's reason, notes or letter.
- Each resolution has a **Keep private** switch that turns AI off for that goal.
- Goals about health, weight, alcohol, drugs, money or relationships are private by default.

### Safety

- For sensitive goals, version 1 uses no AI-written plans. It offers the basic tracker and suggests speaking to a qualified professional where that makes sense.
- The app does not set calorie, weight-loss or medication targets.
- Stopping alcohol or some medicines suddenly can be dangerous. The app says so and recommends medical advice first.

## 5. Three journeys

**Maya, a count goal.** Maya types "read 40 books" and adds the 12 she has in mind. The Gap Filler suggests five more, and she keeps three. She reads 3 books in January and none in February. In March she chooses the original pace and a target of 36. She finishes 37.

**Dev, a vague goal.** Dev types "be less stressed". The app offers three concrete versions, and Dev picks a 20-minute walk, 3 times a week. In a busy April, Dev drops to once a week and returns to three in May. The year shows one continuous story, not a broken streak.

**Sam, a project goal.** Sam types "launch a blog". The AI drafts six steps, and Sam deletes two. Each week the home screen shows only the next step. The blog launches in May, and the resolution closes early with the full fireworks.

## 6. Screens

| Screen | Purpose |
|---|---|
| New resolution | One sentence in, an editable plan out |
| This Week | Next steps and check-ins (home) |
| Resolution page | Milestones, item list, notes and history |
| Year Map | The whole year at a glance |
| Comeback | Replan after falling behind |
| Settings | Reminder file, AI and privacy, Spark, export and delete |

## 7. Data and technology

**Stack:** see section 9 of the [PRD](prd-afterglow.md). Version 1 is hosted on free plans, behind one password.

| Table | Holds |
|---|---|
| `resolutions` | Title, type, target, unit, dates, reason, privacy setting, status |
| `milestones` | Title, target value or step order, due date, reward, completion date |
| `items` | Books on the list, with author, source and status (planned, done, rejected, already read) |
| `checkins` | Date, amount and note |
| `plan_changes` | Old target, new target, date and the choice made |

The user can export everything as JSON and delete everything.

## 8. Scope

### Version 1

Everything in section 3, built in this order:

1. **The loop without AI:** count goals, milestones, This Week, check-in and the Comeback. Usable from this point.
2. **The nudge:** the weekly calendar event.
3. **The Gap Filler:** Gemini suggestions checked against Open Library.
4. **The other goal types:** habit, project and quit.
5. **The spirit:** Year Map, Spark, celebrations and the letter to December.

### Later, if version 1 is still in use in March

- More Gap Filler lists: films, recipes and hikes, each with a trusted source to check against.
- A local model through Ollama for private goals.
- Accounts, then email reminders and a live calendar feed.
- **Year Wrapped:** a December recap that can be shared as an image.
- Plans that others can copy, such as "my 40-book year".

Opening the app to the public needs a fresh look at Gemini's terms. They require users of the API to be 18 or older, describe the service as not for consumer use, and require the paid service for users in the EEA, Switzerland and the UK.

### Not planned

- A block editor or databases
- A full calendar
- Leaderboards, or streaks that reset to zero
- An open-ended chatbot

## 9. How we know it works

| Question | Target |
|---|---|
| Is it usable in time to matter? | A real resolution is being tracked by January 10 |
| Does it survive February? | At least 6 of the 8 weekly check-ins are logged by March 7 |
| Does the Comeback work? | After a missed check-in, the user logs again within two weeks |
| Are the suggestions useful? | At least 2 of every 5 suggested books are added |
| Are the suggestions real? | Every suggested book exists in Open Library |

If check-ins have stopped by March, fix the loop before adding any feature from the "Later" list.

## 10. Open questions

1. Is this for the developer alone, for friends, or for the public? This decides hosting, accounts and the AI service.
2. Is the name Afterglow right? Availability has not been checked.
3. Does the app need to work on a phone from the start? Decided: yes, so hosting is part of version 1.

## Sources

- [Gemini API Additional Terms of Service](https://ai.google.dev/gemini-api/terms), effective March 23, 2026
- [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output)
- [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [Open Library developer API](https://openlibrary.org/developers/api): cache responses, and identify the app in the `User-Agent` header
