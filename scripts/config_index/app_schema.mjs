// Prints the viam-app part config schema as JSON Schema on stdout.
//
// Usage: node scripts/config_index/app_schema.mjs <viam-app clone>
//
// The app's zod schemas import other app modules through SvelteKit's `$lib`
// alias, so this bundles `RawPartConfigSchema` with esbuild (resolved through
// the app's own `vite` dependency) and converts it with zod's `toJSONSchema`.
// Needs the app clone's `ui/node_modules` (`pnpm install --filter ui`).
import { createRequire } from 'node:module';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const appRoot = path.resolve(process.argv[2] ?? '');
const ui = path.join(appRoot, 'ui');
const uiRequire = createRequire(path.join(ui, 'package.json'));
let esbuild;
try {
  esbuild = createRequire(uiRequire.resolve('vite'))('esbuild');
} catch {
  console.error(`error: can't load esbuild from ${ui}/node_modules; run \`pnpm install --filter ui\` in the app clone`);
  process.exit(2);
}

// The schema module's import graph reaches UI code (generated protobuf
// clients that need `buf generate`, Svelte components, SvelteKit's `$app`)
// that can't be resolved or run outside the app's build. None of it shapes the
// config schemas. So in app source files, every import from a package esbuild
// can't resolve is rewritten to read from one stub object whose every property
// (and call result) is the stub again. `stubbed` lists them on stderr. If a
// schema ever starts building from a stubbed value (an enum from a generated
// protobuf client, say), that field's shape goes wrong in the generated diff:
// compare the field against the app source before accepting it.
const stubbed = new Set();
const STUB = `const stub = new Proxy(function () {}, {
  get: (_t, k) => (k === Symbol.toPrimitive ? () => '' : k === Symbol.iterator ? [][Symbol.iterator].bind([]) : stub),
  apply: () => stub,
  construct: () => stub,
});
export default stub;`;
const IMPORT_RE = /^(import|export)\s+(?!type\s)([^;]*?)\s+from\s+['"]([^'"]+)['"];?/gm;
const toDestructure = (names) =>
  names
    .split(',')
    .map((n) => n.trim())
    .filter((n) => n && !n.startsWith('type '))
    .map((n) => n.replace(/\s+as\s+/, ': '))
    .join(', ');

const stubUnresolvable = {
  name: 'stub-unresolvable',
  setup(build) {
    const cache = new Map();
    const resolvable = async (spec, resolveDir) => {
      if (spec.startsWith('.') || spec.startsWith('$lib')) return true;
      if (!cache.has(spec)) {
        const r = await build.resolve(spec, { kind: 'import-statement', resolveDir });
        cache.set(spec, r.errors.length === 0 && !/\.svelte(\.[jt]s)?$/.test(r.path));
      }
      return cache.get(spec);
    };
    build.onResolve({ filter: /^virtual:stub$/ }, () => ({ path: 'stub', namespace: 'stub' }));
    build.onLoad({ filter: /.*/, namespace: 'stub' }, () => ({ contents: STUB, loader: 'js' }));
    // Vite asset imports (`./x.md?raw`, `./y.svg?url`) become empty strings.
    build.onResolve({ filter: /\?[a-z]+$/ }, (args) => ({ path: args.path, namespace: 'asset' }));
    build.onLoad({ filter: /.*/, namespace: 'asset' }, () => ({ contents: 'export default "";', loader: 'js' }));
    build.onLoad({ filter: /\/ui\/src\/.*\.[jt]s$/ }, async (args) => {
      let src = readFileSync(args.path, 'utf8');
      const dir = path.dirname(args.path);
      const edits = [];
      for (const m of src.matchAll(IMPORT_RE)) {
        const [whole, kw, clause, spec] = m;
        if (await resolvable(spec, dir)) continue;
        stubbed.add(spec.split('/').slice(0, spec.startsWith('@') ? 2 : 1).join('/'));
        let out = '';
        const c = clause.trim();
        if (kw === 'export') {
          const inner = c.match(/^\{([\s\S]*)\}$/);
          // Re-exports get private local names: the file may also import the
          // same names for its own use.
          const names = inner
            ? inner[1].split(',').map((n) => n.trim()).filter((n) => n && !n.startsWith('type '))
            : [];
          out = names
            .map((n) => {
              const [from, as = from] = n.split(/\s+as\s+/);
              return `const { ${from}: __re_${as} } = __stub; export { __re_${as} as ${as} };`;
            })
            .join(' ');
        } else {
          const ns = c.match(/^\*\s+as\s+(\w+)$/);
          const parts = c.match(/^(?:(\w+)\s*,?\s*)?(?:\{([\s\S]*)\})?$/);
          if (ns) out = `const ${ns[1]} = __stub;`;
          else if (parts) {
            if (parts[1]) out += `const ${parts[1]} = __stub;`;
            const d = parts[2] ? toDestructure(parts[2]) : '';
            if (d) out += `const { ${d} } = __stub;`;
          }
        }
        edits.push([whole, out]);
      }
      if (edits.length === 0) return undefined;
      for (const [whole, out] of edits) src = src.replace(whole, out);
      return { contents: `import __stub from 'virtual:stub';\n${src}`, loader: path.extname(args.path).slice(1) };
    });
  },
};

const tmp = mkdtempSync(path.join(tmpdir(), 'config-index-'));
try {
  const entry = path.join(tmp, 'entry.ts');
  writeFileSync(
    entry,
    `import { z } from 'zod';
import { RawPartConfigSchema } from '$lib/robot-config/config-schemas';
process.stdout.write(JSON.stringify(z.toJSONSchema(RawPartConfigSchema, { unrepresentable: 'any', io: 'input' }), null, 2));
`
  );
  const out = path.join(tmp, 'out.mjs');
  await esbuild.build({
    entryPoints: [entry],
    bundle: true,
    platform: 'node',
    format: 'esm',
    outfile: out,
    logLevel: 'error',
    alias: { $lib: path.join(ui, 'src/lib') },
    nodePaths: [path.join(ui, 'node_modules')],
    loader: { '.svelte': 'empty', '.css': 'empty', '.svg': 'empty', '.png': 'empty', '.md': 'empty' },
    plugins: [stubUnresolvable],
  });
  console.error(`stubbed imports: ${[...stubbed].sort().join(', ')}`);
  await import(pathToFileURL(out).href);
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
