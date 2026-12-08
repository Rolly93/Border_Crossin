import { describe, expect, it } from "vitest";
import { nextSort, searchRows, sortRows } from "./tableView";

interface Row {
  id: number;
  name: string;
  count: number | null;
  active: boolean;
}

const rows: Row[] = [
  { id: 1, name: "Óscar", count: 10, active: true },
  { id: 2, name: "ana", count: null, active: false },
  { id: 3, name: "Beto", count: 2, active: true },
];
const get = (r: Row, key: keyof Row) => r[key];

describe("nextSort", () => {
  it("cycles asc → desc → none and restarts on another column", () => {
    const asc = nextSort(null, "name");
    expect(asc).toEqual({ key: "name", direction: "asc" });
    const desc = nextSort(asc, "name");
    expect(desc).toEqual({ key: "name", direction: "desc" });
    expect(nextSort(desc, "name")).toBeNull();
    expect(nextSort(desc, "count")).toEqual({ key: "count", direction: "asc" });
  });
});

describe("sortRows", () => {
  it("sorts text ignoring case and accents", () => {
    const ids = sortRows(rows, { key: "name", direction: "asc" }, get).map((r) => r.id);
    expect(ids).toEqual([2, 3, 1]);
  });

  it("sorts numbers numerically with empties last in both directions", () => {
    expect(sortRows(rows, { key: "count", direction: "asc" }, get).map((r) => r.id)).toEqual([
      3, 1, 2,
    ]);
    expect(sortRows(rows, { key: "count", direction: "desc" }, get).map((r) => r.id)).toEqual([
      1, 3, 2,
    ]);
  });

  it("sorts booleans and keeps the input untouched", () => {
    const copy = [...rows];
    expect(sortRows(rows, { key: "active", direction: "asc" }, get)[0].id).toBe(2);
    expect(rows).toEqual(copy);
    expect(sortRows(rows, null, get)).toBe(rows);
  });
});

describe("searchRows", () => {
  const fields = (r: Row) => [r.name, r.count];

  it("matches every word, without accents or case", () => {
    expect(searchRows(rows, "oscar", fields).map((r) => r.id)).toEqual([1]);
    expect(searchRows(rows, "beto 2", fields).map((r) => r.id)).toEqual([3]);
    expect(searchRows(rows, "beto 10", fields)).toEqual([]);
  });

  it("returns the same list for a blank query", () => {
    expect(searchRows(rows, "  ", fields)).toBe(rows);
  });
});
