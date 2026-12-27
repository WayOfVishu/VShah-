import test from "node:test";
import assert from "node:assert/strict";
import { classifyRemote, isTrulyRemote, beforeDisclaimer } from "./remote.js";

const job = (location, description = "", remote_status = null) => ({ location, description, remote_status });

// --- the three things "Remote" can mean ------------------------------------

test("remote across Canada qualifies", () => {
  const r = classifyRemote(job("Remote - Canada", "Work from anywhere in Canada."));
  assert.equal(r.scope, "canada");
  assert.equal(r.isHybrid, false);
  assert.equal(r.qualifies, true);
});

test("US-only remote does not qualify — it needs a TN visa", () => {
  const r = classifyRemote(job("Remote (US)", "This role is US-based. Must reside in the United States."));
  assert.equal(r.scope, "us");
  assert.equal(r.qualifies, false);
});

test("the location field alone is enough to fence a job to the US", () => {
  for (const loc of ["Remote - US", "Remote, USA", "Remote (U.S.)", "Remote - U.S.A.", "REMOTE US", "Remote - United States"]) {
    assert.equal(classifyRemote(job(loc, "Build things.")).scope, "us", loc);
  }
  assert.equal(classifyRemote(job("Remote", "Must be located in the US.")).scope, "us");
});

test("a US mention in the body does not attach to a bare Remote location", () => {
  assert.equal(isTrulyRemote(job("Remote", "Our US team is growing.")), true);
  assert.equal(isTrulyRemote(job("Remote", "Come build great things with us.")), true);
  assert.equal(isTrulyRemote(job("Remote", "Remote in U.S. timezones - Pacific, Mountain, Central")), true);
});

test("remote in Canada or the US still qualifies", () => {
  // Naming the US alongside Canada does not disqualify a job that can be done
  // from Calgary; only a posting that names the US and never Canada is fenced.
  assert.equal(isTrulyRemote(job("Remote", "Open to candidates anywhere in Canada or the US.")), true);
});

test('"remote" that is really hybrid does not qualify', () => {
  const r = classifyRemote(job("Remote", "This is a hybrid role: three days per week in the office."));
  assert.equal(r.isHybrid, true);
  assert.equal(r.qualifies, false);
});

// --- hybrid detection, and its limits --------------------------------------

test("catches the common ways a posting admits to an office", () => {
  const hybridish = [
    "This is a hybrid position.",
    "You will be in office 3 days per week.",
    "Expected to be on-site at least part of the time — 2 days a week in the office.",
    "Must commute to the office weekly.",
    "Our return-to-office policy applies to this role.",
    "Relocation is required for this position.",
  ];
  for (const description of hybridish) {
    assert.equal(classifyRemote(job("Remote", description)).isHybrid, true, description);
  }
});

test('an incidental "onsite" does not make a remote job hybrid', () => {
  // The false positive that would quietly delete real remote jobs: "onsite"
  // appears constantly in unrelated senses.
  const r = classifyRemote(
    job("Remote - Canada", "You will support onsite customer deployments and onsite data centre migrations.")
  );
  assert.equal(r.isHybrid, false);
  assert.equal(r.qualifies, true);
});

test("a stated number of days on site is an office job, whatever the location says", () => {
  for (const description of [
    "On-site in Calgary 5 days per week.",
    "Three days a week in the office.",
    "In office three days per week.",
    "You will work onsite 4 days/week.",
    "Two days in-office each week.",
    "This role is on-site, based out of Toronto.",
    "This role is 100% in-person.",
  ]) {
    assert.equal(isTrulyRemote(job("Remote", description)), false, description);
  }
});

test("days per week that are not about an office do not count", () => {
  for (const description of [
    "Our on-site gym is open 7 days a week.",
    "Our onsite cafeteria serves lunch 5 days a week.",
    "Onsite at customer sites 2 days a week.",
    "Support onsite customer deployments 2 days per week.",
    "You will work 5 days per week from home.",
  ]) {
    assert.equal(isTrulyRemote(job("Remote", description)), true, description);
  }
});

test("a few remote weeks a year do not make an office job fully remote", () => {
  const perk = "We work three days per week in the office. As a perk, we also have up to four weeks per year of fully remote work!";
  assert.equal(classifyRemote(job("New York, NY", perk)).claimsRemote, false);
  assert.equal(isTrulyRemote(job("Remote", perk)), false);
  assert.equal(isTrulyRemote(job("New York, NY", "This role is fully remote.")), true);
});

test('an explicit "100% remote" outranks a stray mention of hybrid', () => {
  // A company describing its general hybrid policy in boilerplate should not
  // flip a role the posting calls fully remote.
  const r = classifyRemote(
    job("Remote", "This role is 100% remote. (Most of our other teams work hybrid from our Toronto office.)")
  );
  assert.equal(r.isHybrid, false);
  assert.equal(r.qualifies, true);
});

// --- what does not claim remote at all -------------------------------------

test("a plain office job is not remote", () => {
  assert.equal(isTrulyRemote(job("Calgary, AB", "Join our downtown team.")), false);
});

test("the connector's remote flag is enough to claim remote", () => {
  assert.equal(isTrulyRemote(job("Anywhere", "", "remote")), true);
});

test("a bilingual REMOTE/TELETRAVAIL location claims remote", () => {
  assert.equal(classifyRemote(job("REMOTE/TELETRAVAIL, ON, CAN")).claimsRemote, true);
});

// --- scope resolution ------------------------------------------------------

test("scope falls back to unknown, and unknown still qualifies", () => {
  // Excluding ambiguous postings would cost more real Canadian jobs than the
  // US noise it removes; the unsponsored-US penalty in scoring.js demotes the
  // ones that smell American instead.
  const r = classifyRemote(job("Remote", "Build things with us."));
  assert.equal(r.scope, "unknown");
  assert.equal(r.qualifies, true);
});

test("reasons explain a disqualification rather than leaving it a mystery", () => {
  const r = classifyRemote(job("Remote", "Hybrid, 3 days per week in the office."));
  assert.ok(r.reasons.some((x) => x.startsWith("hybrid signal:")));
});

// --- boilerplate is not a working arrangement ------------------------------

test("company boilerplate about being a hybrid team does not disqualify a remote role", () => {
  // Wealthsimple ends every posting with this sentence. On a bare \bhybrid\b
  // match it disqualified all 37 of their genuinely remote-in-Canada roles.
  const r = classifyRemote(
    job(
      "Remote (Canada)",
      "🌎 We are a hybrid team with over 1,500 employees across North America. " +
        "The people are one of the best parts of working here."
    )
  );
  assert.equal(r.isHybrid, false);
  assert.equal(r.qualifies, true);
});

test("hybrid still counts when it describes the role itself", () => {
  for (const description of [
    "This is a hybrid role.",
    "We offer a hybrid working model for this position.",
    "The position is hybrid.",
    "Hybrid (3 days in office).",
  ]) {
    assert.equal(classifyRemote(job("Remote", description)).isHybrid, true, description);
  }
});

test("hybrid in the location field always counts", () => {
  // That field is the employer's structured statement of where the job is, so
  // the word there is never incidental.
  assert.equal(classifyRemote(job("Calgary, AB (Hybrid)", "A great opportunity.")).isHybrid, true);
});

// --- disclaimed boilerplate ------------------------------------------------

test("a hybrid policy the posting disowns is not evidence about the role", () => {
  // Anthropic's fellowship listings append the company's full-time-roles
  // policy block and disclaim it one line above. The 25%-in-office "hybrid
  // policy" in that block matched HYBRID_SIGNALS and turned a remote-friendly
  // Canada-eligible posting hybrid, which dropped it entirely: its only other
  // locations are off-list.
  const job = {
    location: "London, UK; Ontario, CAN; Remote-Friendly, United States; San Francisco, CA",
    description: [
      "We are also open to remote fellows in the UK, US, or Canada.",
      "The below are Anthropic's policies for full time roles. These do NOT apply to the Fellows Program.",
      "Location-based hybrid policy: Currently, we expect all staff to be in one of our offices at least 25% of the time.",
    ].join("\n"),
  };

  const verdict = classifyRemote(job);
  assert.equal(verdict.isHybrid, false);
  assert.equal(verdict.qualifies, true);
});

test("a hybrid policy stated before any disclaimer still counts", () => {
  const job = {
    location: "Remote",
    description: [
      "This is a hybrid role: 3 days in office each week.",
      "The below are our policies for full time roles. These do NOT apply to contractors.",
    ].join("\n"),
  };

  assert.equal(classifyRemote(job).isHybrid, true, "the disclaimer must not retroactively erase a real signal");
});

test("beforeDisclaimer keeps everything when nothing is disclaimed", () => {
  const body = "Fully remote across Canada. Hybrid role, 2 days in office.";
  assert.equal(beforeDisclaimer(body), body);
});
