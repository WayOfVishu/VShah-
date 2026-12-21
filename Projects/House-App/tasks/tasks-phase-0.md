# Tasks: Phase 0 (no code, no purchase)

Source: [prd-house-app.md](prd-house-app.md) (§4.0 requirements 1–8, §8 success metrics, §9 open questions)

Started 2026-12-21. The PRD aimed to finish Phase 0 within 2 weeks of 2026-11-09, so it's running late. Two things are time-sensitive, so do those first:

- **It's winter.** Set up the freeze alert (task 1.0) before anything else. It takes 10 minutes and protects the pipes while the rest is still undone.
- **The builder's repair visit was booked for 2026-11-24.** Inspect those repairs and report anything still open to the builder in writing (task 2.0) while the visit is recent.

## Relevant Files

- `Projects/House-App/.gitignore` - Keeps house data out of the public repo. Created with this task list.
- `Projects/House-App/templates/house-inventory.csv` - Empty inventory template: header row only. The columns match what the Phase 2 importer (PRD requirement 21) will read.
- `Projects/House-App/templates/defect-list.csv` - Empty defect-list template: header row only. The columns match Phase 2's Defect log entries (PRD requirement 30).

### Notes

- **House data never goes in this repo.** The repo is public. That includes the filled-in inventory, the defect list, photos, model and serial numbers, setup codes, Wi-Fi details and the address. Copy the templates somewhere outside the repo and fill in the copies. `*.csv` is gitignored as a backstop; only the two empty templates are allowed through.
- **Where the real files live:** a spreadsheet you both can edit from your phones works best, for example a Google Sheet or an Apple Numbers file shared over iCloud. Import the template's header row, then export to CSV when Phase 2 needs it. This is the same open question as PRD §9 question 5 (where backups go), so it's fine to pick the same place for both.
- **Photos:** keep them in one shared album or folder per purpose ("House inventory", "House defects", "House exterior 2026-12"). The spreadsheets refer to photos by file name or album, they don't contain them.
- Nothing in this list needs a purchase or any code.

### Inventory columns (`house-inventory.csv`)

| column | what goes in it |
|---|---|
| `name` | What it is: "Furnace", "Water heater", "Main water shutoff" |
| `category` | One of: Appliance, System, Room, Utility, Contact, Document, Note |
| `location` | Where in the house: "Basement mechanical room" |
| `brand`, `model`, `serial` | From the rating plate. Leave blank for locations and rooms. |
| `install_date` | YYYY-MM-DD. For a new build, usually the possession date or the date on the unit. |
| `warranty_end` | YYYY-MM-DD, if the item has its own manufacturer warranty |
| `consumable` | Filter, pad or bulb size, for example "16x25x1 MERV 8" |
| `where_to_buy` | Store or link for the consumable |
| `tags` | Comma-free words separated by spaces, for example "hvac winter" |
| `notes` | Anything else, including which photo shows it |

### Defect list columns (`defect-list.csv`)

| column | what goes in it |
|---|---|
| `date_found` | YYYY-MM-DD |
| `room` | Where |
| `description` | What's wrong, in a sentence the builder will understand |
| `photo` | Photo file name or album reference |
| `coverage` | Which warranty period covers it: `1yr` (materials and labour, ends 2027-10-20), `2yr` (delivery and distribution systems, ends 2028-10-20), `5yr` (building envelope, ends 2031-10-20), `10yr` (structure, ends 2036-10-20) |
| `source` | `check-in` (reported at the 2026-10-20 walkthrough) or `found-later` |
| `reported_on` | YYYY-MM-DD you reported it to the builder in writing, or blank |
| `builder_ref` | The builder's ticket or reference number, if they gave one |
| `status` | `open`, `fixed` or `disputed` |
| `fixed_on` | YYYY-MM-DD, when status is `fixed` |
| `notes` | Anything else |

## Instructions for Completing Tasks

**IMPORTANT:** As you complete each task, you must check it off in this markdown file by changing `- [ ]` to `- [x]`. This helps track progress and ensures you don't skip any steps.

Example:
- `- [ ] 1.1 Read file` → `- [x] 1.1 Read file` (after completing)

Update the file after completing each sub-task, not just after completing an entire parent task. Record **results** here only when they are generic (for example "thermostat supports Matter: yes"). Model numbers, codes and anything house-specific go in the private spreadsheet, not in this file.

## Tasks

- [ ] 0.0 Set up the private files
  - [ ] 0.1 Pick where the private spreadsheets and photos live (see Notes). Both of you need edit access.
  - [ ] 0.2 Create the inventory spreadsheet from `templates/house-inventory.csv` and the defect list from `templates/defect-list.csv`
  - [ ] 0.3 Create the shared photo albums or folders: "House inventory", "House defects", "House exterior"
  - [ ] 0.4 Answer open question 4: is your wife's computer a Mac or Windows, personal or work? (A work laptop may block Tailscale.) Answer: _______
- [ ] 1.0 Freeze protection, today (PRD requirement 5)
  - [ ] 1.1 In the Honeywell Home / Resideo app, find the thermostat's low-temperature (or "indoor temperature") alert and turn it on at 15 °C
  - [ ] 1.2 Make sure both phones get it: either both of you sign in to the same Resideo account, or share access from the account owner's app
  - [ ] 1.3 Turn on the app's offline/connection-lost alert too, if it has one
  - [ ] 1.4 Test it once if the app allows (raise the alert threshold above the current room temperature, confirm both phones get a push, then set it back to 15 °C)
- [ ] 2.0 Builder deficiency repairs from 2026-11-24 (PRD requirement 1)
  - [ ] 2.1 Find the check-in deficiency list from the 2026-10-20 walkthrough. Enter each item into the defect list with `source` = `check-in`.
  - [ ] 2.2 Walk the house and inspect every item that was supposed to be repaired. Photograph each one, fixed or not.
  - [ ] 2.3 Set each item's `status` to `fixed` (with `fixed_on`) or `open`
  - [ ] 2.4 Email the builder a list of every item still open, with photos. Keep the email; it's your written record. Fill in `reported_on` and any `builder_ref` they send back.
  - [ ] 2.5 Add any new defects you've noticed since check-in, with `source` = `found-later`, and include them in the same email
- [ ] 3.0 Record the thermostat (PRD requirement 2, open question 2)
  - [ ] 3.1 Pull the thermostat faceplate off its wall plate. Photograph the label on the back.
  - [ ] 3.2 Record the exact model number, and any HomeKit or Matter setup code, in the inventory (a Document or Note row)
  - [ ] 3.3 Look up the model: does it support Matter, HomeKit, or only the Resideo cloud? Write the generic answer here: _______
- [ ] 4.0 Lights and switches (PRD requirement 3, open question 3)
  - [ ] 4.1 Photograph a few light switches (with the cover off, power off at the breaker, to see whether a neutral wire is in the box) and a few bulbs
  - [ ] 4.2 Record whether any bulbs or switches are already smart, and whether the switch boxes have neutral wires. Generic answer here: _______
- [ ] 5.0 Reset or take over inherited access (PRD requirement 4)
  - [ ] 5.1 Thermostat: make sure the Resideo account is yours, not the builder's or a previous installer's. Remove any users you don't recognize.
  - [ ] 5.2 Garage door openers: clear the opener's remote memory (the "learn" button), then re-pair only the remotes you have. If it has a Wi-Fi app (for example myQ), take it over or reset it.
  - [ ] 5.3 Smart locks or keypads, if any: change every code and remove inherited users
  - [ ] 5.4 Wi-Fi: change the router's admin password from the default, and change the Wi-Fi password if anyone outside the household knows it
  - [ ] 5.5 Write the new codes in a password manager, **not** in the spreadsheet (PRD §5: no alarm codes, door codes or passwords in House App)
- [ ] 6.0 House inventory walk-through (PRD requirement 6)
  - [ ] 6.1 Mechanical room: furnace, water heater, HRV (if any), humidifier (if any), water softener (if any), sump pump. Photograph each rating plate. Record the furnace filter size.
  - [ ] 6.2 Kitchen and laundry appliances: fridge, range, dishwasher, microwave, hood fan, washer, dryer
  - [ ] 6.3 Key locations as Utility rows: main water shutoff, gas meter and shutoff, electrical panel. Photograph the breaker map; if it's blank or wrong, note that.
  - [ ] 6.4 Outside: outdoor tap shutoffs, sprinkler system (if any), A/C condenser (if any), window wells, downspouts
  - [ ] 6.5 Contacts: builder warranty contact, furnace installer, utilities. Category `Contact`.
  - [ ] 6.6 Documents: where the paper manuals, the warranty certificate and the purchase contract are kept. Category `Document`.
  - [ ] 6.7 Answer open question 7 here: HRV? _______ Whole-home humidifier? _______
- [ ] 7.0 Exterior photo record (PRD requirement 7)
  - [ ] 7.1 Photograph the roof (from the ground or a window), every side of the siding, and every window, in daylight. Keep the original files: the photo date is the evidence for a future hail claim.
- [ ] 8.0 Apple Reminders trial (PRD requirement 8)
  - [ ] 8.1 Create a shared Apple Reminders list called "House" and share it with your wife
  - [ ] 8.2 Add the first few real tasks (furnace filter, humidifier pad, smoke/CO detector test) with due dates and assignees
  - [ ] 8.3 Use only that list for 2 weeks (until about 2027-01-04 if started today). Keep a running note of what it couldn't do. That note sets Phase 2's scope.
- [ ] 9.0 Close out Phase 0
  - [ ] 9.1 Update the PRD: mark open questions 2, 3, 4, 5 and 7 resolved with the generic answers (no model numbers or codes)
  - [ ] 9.2 Confirm the 1-year defect-list deadline is in both calendars: submit before **2027-10-20**, with a full walk-through in August/September 2027
  - [ ] 9.3 Only now move on to [tasks-hardware-setup.md](tasks-hardware-setup.md) (Phase 1). Its task 5.0 depends on 3.3 above.
