// Run the generated Pagefind index in Node, serving only the local index files.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const { values, positionals } = parseArgs({
  options: { "index-only": { type: "boolean" } },
  allowPositionals: true,
});
const root = pathToFileURL((positionals[0] ?? "public") + "/");
globalThis.fetch = async (request) => {
  const url = new URL(request, "https://pybamm.org");
  assert.equal(url.origin, "https://pybamm.org");
  assert.ok(url.pathname.startsWith("/pagefind/"));
  return new Response(await readFile(new URL(url.pathname.slice(1), root)));
};

const index = await import(new URL("pagefind/pagefind.js", root));
await index.options({ basePath: "/pagefind/", baseUrl: "/" });

// A deploy needs a readable, populated index, even when new pages change the ranking.
const sample = await index.search("PyBaMM");
assert.ok(sample.results.length, "No results for PyBaMM");
assert.match((await sample.results[0].data()).url, /^\//);
const { results } = await index.search("page not found");
for (const result of results) {
  assert.notEqual((await result.data()).url, "/404/");
}
console.log("Search index and 404 exclusion passed.");

if (!values["index-only"]) await checkRankings();

async function checkRankings() {
  const queries = {
    "how to cite": "/publications/",
    "release notes": "/changelog/",
    "battery modelling": "/battery-modelling/",
    "DFN model": "/battery-modelling/dfn/",
    "parameter sets": "/battery-modelling/parameter-sets/",
    "training videos": "/training/",
    documentation: "/learn/",
    install: "/learn/",
    conference: "/conference/",
    jobs: "/jobs/",
    GSoC: "/gsoc/",
  };
  for (const [query, expected] of Object.entries(queries)) {
    const { results } = await index.search(query);
    const urls = await Promise.all(
      results.slice(0, 3).map(async (result) => (await result.data()).url)
    );
    assert.ok(
      urls.includes(expected),
      `Expected ${expected} in the top three results for "${query}", got ${JSON.stringify(urls)}`
    );
  }
  console.log("Search rankings passed.");
}
