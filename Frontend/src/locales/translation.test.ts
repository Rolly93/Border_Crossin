import { describe, expect, it } from 'vitest';
import es from './es/translation.json';
import en from './en/translation.json';

type Tree = { [key: string]: string | Tree };

function flatten(tree: Tree, prefix = ''): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [key, value] of Object.entries(tree)) {
    const path = prefix ? `${prefix}.${key}` : key;
    if (typeof value === 'string') {
      out[path] = value;
    } else {
      Object.assign(out, flatten(value, path));
    }
  }
  return out;
}

const placeholders = (text: string) => (text.match(/\{\{\s*\w+\s*\}\}/g) ?? []).sort();

describe('traducciones', () => {
  const flatEs = flatten(es as Tree);
  const flatEn = flatten(en as Tree);

  it('español e inglés tienen las mismas llaves', () => {
    expect(Object.keys(flatEn).sort()).toEqual(Object.keys(flatEs).sort());
  });

  it('ningún texto está vacío', () => {
    const empty = [...Object.entries(flatEs), ...Object.entries(flatEn)].filter(([, v]) => !v.trim());
    expect(empty).toEqual([]);
  });

  it('las variables {{x}} coinciden en los dos idiomas', () => {
    const mismatched = Object.keys(flatEs).filter(
      (key) => key in flatEn && placeholders(flatEs[key]).join() !== placeholders(flatEn[key]).join(),
    );
    expect(mismatched).toEqual([]);
  });
});
