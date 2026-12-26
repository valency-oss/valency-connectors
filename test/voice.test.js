import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { test } from "node:test";
import { providers } from "../scripts/sync-skills.mjs";

const script = "skills/voice/scripts/measure.py";
const read = (path) => readFileSync(path, "utf8");

function measure(t, papers, review, discovery) {
  const dir = mkdtempSync(join(tmpdir(), "voice-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const sample = join(dir, "sample.json");
  writeFileSync(sample, JSON.stringify(papers));
  const args = ["-B", script, sample, dir];
  if (discovery) {
    const file = join(dir, "valency.json");
    writeFileSync(file, JSON.stringify(discovery));
    args.push("--valency", file);
  }
  if (review) {
    const selected = join(dir, "review.json");
    writeFileSync(selected, JSON.stringify(review));
    args.push("--review", selected);
  }
  const proc = spawnSync("python3", args, { encoding: "utf8" });
  if (proc.error) throw proc.error;
  assert.equal(proc.status, 0, proc.stderr);
  const csv = (name) => read(join(dir, name + ".csv")).trim().split("\n").slice(1);
  const rhythm = join(dir, "rhythm.json");
  const lookup = (...args) => spawnSync("python3", ["-B", script, rhythm, ...args], { encoding: "utf8" });
  return { ...JSON.parse(read(rhythm)), csv, lookup };
}

test("each provider ships the exact local voice analyzer", () => {
  for (const provider of providers) {
    assert.equal(read("plugins/" + provider + "/valency/" + script), read(script));
  }
});

test("voice routes researcher discovery to Valency and stops on denial", () => {
  const skill = read("skills/voice/SKILL.md").replace(/\s+/g, " ");
  assert.match(skill, /Discover papers only through Valency Bond/);
  assert.match(skill, /Never use web search/);
  assert.match(skill, /On a 401 or 403, stop discovery/);
  assert.match(skill, /ORG_CLIENT_NOT_APPROVED.*same connection/);
  assert.match(skill, /get_author_profile.*get_author_papers.*truncated.*byline_confirmed: true/);
  assert.match(skill, /--valency valency.json/);
});

test("automatic directories follow the verified surname, initial and ORCID suffix", (t) => {
  const dir = mkdtempSync(join(tmpdir(), "voice-auto-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  writeFileSync(join(dir, "sample.json"), JSON.stringify([{ id: "a", position: 1, passages: ["Stars vary."] }]));
  function run(person, ...args) {
    const flags = [];
    if (person) {
      const profile = { query_type: "author_profile", status: "resolved", person };
      const pages = [{ ...profile, query_type: "author_papers", papers: [{ id: "a" }] }];
      writeFileSync(join(dir, "valency.json"), JSON.stringify({ profile, pages }));
      flags.push("--valency", "valency.json");
    }
    return spawnSync("python3", ["-B", resolve(script), "sample.json", ...flags, ...args],
      { cwd: dir, encoding: "utf8" });
  }
  const person = { display_name: "Díaz-Ruiz, M.", author_id: "A_123", orcid: "https://orcid.org/0000-0000-0000-001X" };
  const result = run(person);
  assert.equal(result.status, 0, result.stderr);
  const folder = join("voices", "diazruiz_m_001x");
  assert.equal(result.stdout.trim(), folder);
  assert.equal(JSON.parse(read(join(dir, folder, "author.json"))).orcid, "0000-0000-0000-001X");
  assert.equal(JSON.parse(read(join(dir, folder, "rhythm.json"))).all.papers, 1);
  assert.equal(run(person).status, 0);
  assert.match(run({ ...person, orcid: "0000-0001-0000-001X" }).stderr, /matching identity/);
  assert.match(run(person, "--orcid", "0000-0001-0000-001X").stderr, /conflicts/);
  assert.equal(run({ display_name: "M. Diaz", author_id: "A_123" }).stdout.trim(), join("voices", "diaz_m_a123"));
  assert.equal(run(null, "--family-name", "de la Cruz", "--given-name", "Anne").stdout.trim(),
    join("voices", "delacruz_a_noorcid"));
  assert.match(run(null, "--family-name", "../", "--given-name", "A").stderr, /family-name/);
  assert.match(run(null, "--family-name", "Smith", "--given-name", "A", "--orcid", "001X").stderr, /full ORCID/);
});

test("Valency discovery rejects unconfirmed, mixed, denied and outside records", (t) => {
  const profile = { query_type: "author_profile", status: "resolved", person: { author_id: "researcher" } };
  const page = { ...profile, query_type: "author_papers", truncated: true,
    papers: [{ id: "a" }, { id: "other", identity_confirmed: false }] };
  const run = (id, overrides = {}) => measure(t,
    [{ id, position: 1, passages: ["Stars vary."] }], null, { profile, pages: [page], ...overrides });
  assert.equal(run("a").all.papers, 1);
  assert.throws(() => run("unlisted"), /outside confirmed/);
  assert.throws(() => run("other"), /outside confirmed/);
  assert.throws(() => run("a", { profile: { error_code: "FORBIDDEN" } }), /resolved/);
  assert.throws(() => run("a", { pages: [{ ...page, degraded: true }] }), /non-degraded/);
  assert.throws(() => run("a", { pages: [{ ...page, person: { author_id: "namesake" } }] }), /Different Valency/);
  const check = { paper_id: "extra", response: { ...profile, byline_confirmed: true } };
  assert.equal(run("extra", { checks: [check] }).all.papers, 1);
  assert.throws(() => run("extra", { checks: [{ ...check, response: profile }] }), /Unconfirmed/);
});

test("rhythm counts observed successors only within continuous passages", (t) => {
  const result = measure(t, [
    { id: "a", position: 1, passages: [
      ["We searched.", "No stars varied.", "We checked.", "None.", "We stopped."],
      "One target. Data were limited.",
    ] },
    { id: "b", position: 2, passages: ["See Fig. 2 for 1.5 days. We agree."] },
  ]);
  const first = result.by_position[1];
  assert.deepEqual(result.papers.a.lengths, [[2, 3, 2, 1, 2], [2, 3]]);
  assert.deepEqual(result.papers.b.lengths, [[6, 2]]);
  assert.equal(first.exact[2].p, 4 / 7);
  assert.equal(first.exact[2].successors, 3);
  assert.deepEqual(first.exact[2].next, { 1: { count: 1, p: 1 / 3 }, 3: { count: 2, p: 2 / 3 } });
  assert.deepEqual(result.by_position[2].exact[2].next, {});
  assert.equal(result.all.pairs, 6);
  assert.equal(result.all.bands["1-15"].next["1-15"].p, 1);
  assert.equal(result.csv("candidates").some((line) => line.includes("stopped one")), false);
});

test("bands include their upper edges and preserve terminal sentences", (t) => {
  const run = [15, 16, 30, 31].map((n) => "star ".repeat(n).trim());
  const { all } = measure(t, [{ id: "edges", position: 1, passages: [run] }]);
  assert.equal(all.bands["1-15"].next["16-30"].p, 1);
  assert.equal(all.bands["16-30"].next["31+"].p, 0.5);
  assert.equal(all.bands["31+"].successors, 0);
  assert.equal(all.median, 23);
});

test("lookup exposes exact and broader support without guessing unseen rows", (t) => {
  const data = measure(t, [
    { id: "one", position: 1, passages: ["We searched. No stars varied."] },
    { id: "two", position: 2, passages: ["We observed. Nothing."] },
  ]);
  const query = (...args) => JSON.parse(data.lookup("--after", ...args).stdout);
  const first = query("2", "--position", "1");
  assert.deepEqual(first.exact, data.by_position[1].exact[2]);
  assert.deepEqual(first.binned, data.by_position[1].bands["1-15"]);
  assert.equal(query("2").exact.successors, 2);
  assert.equal(query("3").exact.successors, 0);
  assert.equal(query("4").exact, null);
  assert.equal(query("31").binned, null);
  assert.match(data.lookup("--after", "1", "--position", "3").stderr, /No works/);
});

test("reviewed vocabulary ranks distinct lead works over repeats and caps lists", (t) => {
  const terms = Array.from({ length: 110 }, (_, i) =>
    "term" + String.fromCharCode(97 + Math.floor(i / 26), 97 + i % 26));
  const { csv } = measure(t, [
    { id: "a", position: 1, passages: ["By far. " + terms.join(" ") + "."] },
    { id: "b", position: 1, passages: ["By far the clearest."] },
    { id: "c", position: 2, passages: ["In sum. In sum. In sum."] },
  ], { idioms: ["in sum", "by far", "in sum"], uncommon_words: terms });
  assert.deepEqual(csv("idioms"), ["1,by far,2,2,2,2,a|b", "2,in sum,0,1,3,0,c"]);
  assert.equal(csv("uncommon_words").length, 100);
});

test("duplicate works and invented or cross-boundary expressions fail", (t) => {
  const paper = { id: "a", position: 1, passages: ["We test. We learn."] };
  assert.throws(() => measure(t, [paper, paper]), /repeated work/);
  assert.throws(() => measure(t, [paper], { idioms: ["test we"], uncommon_words: [] }), /absent/);
});
