import { createRequire } from 'module';
const require = createRequire(import.meta.url);
// Playwright is preinstalled globally in Claude cloud sessions; resolve it from there.
const pw = require('/opt/node-tools/node_modules/playwright');
export const chromium = pw.chromium;
