// Exercise the dashboard's actual formatters without a browser or network.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const src = fs.readFileSync(__dirname + "/../app.js", "utf8");
const logic = src.slice(src.indexOf("function checkState("), src.indexOf("async function verification("));
const { checkState, stateDetail } = vm.runInNewContext(logic + "\n({checkState, stateDetail})");

const stale = "live (bot-protected, reachable in a browser)";
for (const [check, expected] of [
  [null, "Missing"], [undefined, "Missing"],
  [{status: 200}, "OK"], [{status: 204}, "OK"],
  [{status: 403, note: stale}, "Blocked"], [{status: 407, note: stale}, "Blocked"],
  [{status: 500}, "Failed"], [{status: null, note: stale}, "Failed"],
  [{status: "200"}, "Failed"], [{status: 302}, "Failed"]
]) {
  const state = checkState(check);
  assert.equal(state, expected);
  assert.doesNotMatch(stateDetail(state, check), /reachable in a browser/);
}
assert.match(stateDetail("Blocked", {status: 407}), /proxy auth/);
assert.match(stateDetail("Blocked", {status: 403}), /denied/);
console.log("Dashboard status and details passed");
