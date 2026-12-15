// Exports the app's part config zod schema as JSON Schema. Not a test:
// scripts/generate_config_index.py copies this file into a viam-app clone's
// ui/src/, runs it with vitest so the app's own module resolution applies,
// and deletes it. Writes the schema to the path in OUT.
import { writeFileSync } from 'node:fs';
import { it } from 'vitest';
import { z } from 'zod';

import { RawPartConfigSchema } from '$lib/robot-config/config-schemas';

it('exports the part config JSON Schema', () => {
  const schema = z.toJSONSchema(RawPartConfigSchema, {
    // Describe what a user writes, before transforms run.
    io: 'input',
    // Refinements and variable placeholders have no JSON Schema form.
    unrepresentable: 'any',
  });
  writeFileSync(process.env.OUT!, `${JSON.stringify(schema, null, 2)}\n`);
});
