import { test } from "node:test";
import assert from "node:assert/strict";
import {
  createSessionId,
  titleFromQuestion,
  filterSessionsByTitle,
  shouldStartNewChat,
} from "./sessionUtils.js";

test("createSessionId uses s- prefix", () => {
  assert.match(createSessionId(), /^s-/);
  assert.notEqual(createSessionId(), createSessionId());
});

test("titleFromQuestion trims and truncates", () => {
  assert.equal(titleFromQuestion("  你好  "), "你好");
  assert.equal(titleFromQuestion("abcdefghijabcdefghijabcdX"), "abcdefghijabcdefghijabcd…");
  assert.equal(titleFromQuestion("a".repeat(24)), "a".repeat(24));
});

test("filterSessionsByTitle is case-insensitive and empty query returns all", () => {
  const sessions = [{ title: "AI 市场" }, { title: "汽车出海" }];
  assert.equal(filterSessionsByTitle(sessions, "").length, 2);
  assert.deepEqual(filterSessionsByTitle(sessions, "ai").map((s) => s.title), ["AI 市场"]);
  assert.equal(filterSessionsByTitle(sessions, "没有").length, 0);
});

test("shouldStartNewChat only when current thread has messages", () => {
  assert.equal(shouldStartNewChat(0), false);
  assert.equal(shouldStartNewChat(2), true);
});
