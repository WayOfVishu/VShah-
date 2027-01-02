# Tasks: Afterglow, phases 1a and 1b

Source: [prd-afterglow.md](prd-afterglow.md). Numbers in brackets are PRD requirements. Read the PRD's section 6 before starting task 3.0.

Phase 1a is tasks 0.0 to 5.0, due January 10, 2027. Phase 1b is tasks 6.0 and 7.0, due January 17, 2027.

## Relevant Files

Paths are relative to `Projects/Resolution-App/` unless they start with the repository root.

- `app.py` - Entry point for Vercel, and for running the app on a computer during development.
- `vercel.json` - Security headers for the files Vercel serves itself.
- `requirements.txt` - Python packages the app needs to run.
- `.env.example` - Lists the settings the app needs, without real values. The real `.env` is already ignored by Git.
- `README.md` - Setup guide: database, password, hosting and backup.
- `pytest.ini` - Test settings, in the same style as `Projects/League-ML/pytest.ini`.
- `db/schema.sql` - PostgreSQL tables.
- `afterglow/__init__.py` - Creates the Flask app and applies the login and network protections.
- `afterglow/db.py` - Opens connections and creates tables. Follow the pattern in `Projects/League-ML/leagueml/storage/db.py`.
- `afterglow/plan.py` - Calculation rules. Uses no database and no Flask.
- `afterglow/routes.py` - REST API.
- `afterglow/calendar.py` - Builds the `.ics` file.
- `public/index.html`, `public/app.js`, `public/style.css` - All screens, in plain JavaScript.
- `public/icon.svg` - Icon for the browser tab.
- `tests/conftest.py` - Connects tests to a separate test database.
- `tests/test_plan.py` - Tests for the calculation rules.
- `tests/test_api.py` - Tests for the API and network protections.
- `tests/test_calendar.py` - Tests for the `.ics` file.
- `Virtual Environments/Requirements/afterglow.txt` (repository root) - The same packages plus pytest, for development.

### Notes

- Run tests from `Projects/Resolution-App/` with `python -m pytest`, using the project's virtual environment.
- Pass today's date into functions as an argument. Tests can then use any date without changing the clock.
- Never run tests against the real database.

## Instructions for Completing Tasks

**IMPORTANT:** As you complete each task, check it off in this file by changing `- [ ]` to `- [x]`. Update the file after each sub-task, not only after a whole parent task.

## Tasks

- [x] 0.0 Create feature branch
  - [x] 0.1 Create and check out the branch: `git checkout -b Project/Resolution-App`
- [ ] 1.0 Put the app online, on Vercel and Neon [29]. Steps are in the README
  - [ ] 1.1 Create a Neon project with Postgres 17, and copy the pooled connection string
  - [ ] 1.2 Merge the branch into `main` on GitHub
  - [ ] 1.3 Import the repository on Vercel with the root directory `Projects/Resolution-App`, and set `DATABASE_URL`, `APP_PASSWORD` and `APP_TIMEZONE` for Production only
  - [ ] 1.4 Open the address on the phone with Wi-Fi off, log in, and confirm that the date in the New resolution form is right
  - [ ] 1.5 Confirm that the address with `/api/resolutions` added asks a logged-out browser to log in
- [x] 2.0 Build the app skeleton, phase 1a database tables and network protections [29, PRD section 9]
  - [x] 2.1 Add `afterglow.txt` with `flask>=3.1`, `psycopg[binary]>=3.2`, `python-dotenv` and `pytest`, then create a virtual environment named `afterglow` in `Virtual Environments/`
  - [x] 2.2 Create `.env.example` with the database address, password, time zone, allowed hosts and test database address
  - [x] 2.3 Write `schema.sql` with the `resolutions` and `checkins` tables. Add database checks for a target of 1 or more, a check-in amount of 0 or more, and a start date that is not after the deadline
  - [x] 2.4 Write `db.py` to open a connection, commit on success, roll back on error and create missing tables. Always pass values as query parameters
  - [x] 2.5 Write the Flask app and `app.py`. Serve `public/`, and keep debug mode off
  - [x] 2.6 Accept only the configured hosts, using Flask's `TRUSTED_HOSTS` setting
  - [x] 2.7 Reject any request that changes data unless its content type is JSON. Do not add cross-origin (CORS) headers
  - [x] 2.8 Test that an unknown host, a non-JSON change and a normal request each get the right response
  - [x] 2.9 Add the password login and its screen. Test that every API route refuses a visitor who has not logged in
  - [x] 2.10 Calculate today's date in the user's time zone, not the server's
- [x] 3.0 Write and test the calculation rules for pace, due dates and next unit [PRD section 6]
  - [x] 3.1 Write functions for days in a plan, pace, and the due date of unit *n*. Use whole numbers or `fractions.Fraction`, never floating-point numbers
  - [x] 3.2 Write functions for the next unit and days overdue. Return no next unit when the target is reached
  - [x] 3.3 Test the worked example: with 3 of 40 books on March 1, book 4 was due on February 6 and is 23 days overdue
  - [x] 3.4 Test that book 7 of 40 is due on March 5
  - [x] 3.5 Test targets of 4, 12, 24, 40, 52 and 100: the last unit is always due on the deadline
  - [x] 3.6 Test a plan that starts mid-year, a one-day plan and a target larger than the number of days
- [x] 4.0 Create a count goal with a plain form [1, 4, 6, 8]
  - [x] 4.1 Add API routes to create a resolution and list active resolutions
  - [x] 4.2 Check input on the server: the title and unit are filled in, the target is a whole number of 1 or more, and the deadline is not before today
  - [x] 4.3 Check the start date: not in the future, not after the deadline and not before January 1 of the current year
  - [x] 4.4 Return messages that say how to fix each problem
  - [x] 4.5 Build the form with the heading "In 2027, I will…", taking the year from the server's date. Default the start date to today and the deadline to December 31
  - [x] 4.6 Show each error beside its field, and keep what the user typed
  - [x] 4.7 Test valid input and each kind of rejected input
- [ ] 5.0 Build This Week and check-ins, then track a real resolution by January 10 [13, 15 to 19, 27, 30]
  - [x] 5.1 Add API routes to create, list, edit and delete check-ins. Progress is always the sum of check-ins, never a stored total
  - [x] 5.2 Reject check-in dates before the original start date or after today, and amounts that are not whole numbers of 0 or more
  - [x] 5.3 Build This Week as the home screen: one next step per active resolution, with its due date and progress
  - [x] 5.4 Handle the edge cases on This Week: no resolutions yet, target reached, and deadline passed
  - [x] 5.5 Add the **+1** button and an **Undo** action that removes the check-in just made. Disable the button while saving, so a double tap does not count twice
  - [x] 5.6 Add a form for another amount, an earlier date and an optional one-line note
  - [x] 5.7 Add the button "Nothing this week, still here", which saves a 0
  - [x] 5.8 Add a check-in list for each resolution, with edit and delete
  - [x] 5.9 Display user text with `textContent`, never `innerHTML`. Test with a title that contains HTML
  - [x] 5.10 Check every screen at 360 pixels wide, with a keyboard only, and with a label on every input. Use no red and no "failed" wording for late goals
  - [x] 5.11 Test several check-ins in one week, a 0, a late entry, an edit and a delete
  - [x] 5.12 Write the README setup guide, and include a `pg_dump` backup command
  - [ ] 5.13 Create a real resolution and check in from the phone in three taps or fewer. Then run the first backup
- [ ] 6.0 Build the Comeback, replanning and plan history by January 17 [5, 20 to 26]
  - [ ] 6.1 Back up the real database, then add the `plan_changes` table without changing existing data
  - [ ] 6.2 Add the optional question "Why does this matter to you?" to the goal form. Let the user add a reason to an existing goal
  - [ ] 6.3 In `plan.py`, calculate starting progress from check-ins dated on or before the latest replan. Use it in pace and due dates
  - [ ] 6.4 Write the missed-week rule. Ignore weeks that began before the goal was created or last replanned
  - [ ] 6.5 Write the Comeback rule: 14 or more days overdue, or two missed full weeks and no check-in this week. Respect the "hidden until" date
  - [ ] 6.6 Calculate the three options: a new pace, a target at the original pace and a target at the actual pace. Hide or merge targets as requirement 23 says
  - [ ] 6.7 Test the remaining worked example: 37 books in 306 days, and right-sized targets of 36 and 18
  - [ ] 6.8 Test every row in the "More cases to test" table in PRD section 6
  - [ ] 6.9 Add API routes to get the Comeback options, replan, choose "Not now", edit a goal and retire a goal. Calculate the numbers again on the server when saving. Save the goal and its `plan_changes` row in one transaction
  - [ ] 6.10 Build the first Comeback step: a welcome, the user's reason, and "Anything you haven't logged?" If nothing is added and this week has no check-in, save a 0
  - [ ] 6.11 Build the second step: show replan choices only if the next unit is overdue or the user opened the Comeback. Otherwise, say that the plan is on track and close
  - [ ] 6.12 Make "Not now", and leaving the choices without picking one, hide the Comeback for 14 days. Save this when the choices first appear, and clear it after a replan, so that closing the browser also counts
  - [ ] 6.13 Build the resolution page with check-ins, plan history and a button that opens the Comeback at any time
  - [ ] 6.14 Test the full flow on the phone with a test goal in the test database
- [ ] 7.0 Add the weekly calendar event by January 17 [33 to 35]
  - [ ] 7.1 Write a function that builds an `.ics` file with one weekly repeating event titled "Afterglow check-in". Use local time without a time zone, so the event stays at 7 pm all year
  - [ ] 7.2 Add a download route that accepts a day and time, defaults to Sunday at 7 pm and rejects invalid values
  - [ ] 7.3 Build the Settings screen with a day, a time and a download button
  - [ ] 7.4 Test the day, time, weekly repeat and line endings, and that the file contains no resolution title
  - [ ] 7.5 Import the file into Google Calendar (on the web), Apple Calendar and Outlook. Record any calendar you could not test
  - [ ] 7.6 Run all tests, then use the app for one week before starting phase 2
