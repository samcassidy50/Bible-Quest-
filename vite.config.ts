/// <reference types="vitest/config" />
import { defineConfig, type Plugin } from 'vite';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

/** Where the content review page (review.html) keeps proposed wording changes. */
const REVIEW_EDITS = resolve(__dirname, 'content/review/edits.json');

/**
 * Dev server only: lets review.html load and save content/review/edits.json, so proposed edits
 * live in the repo instead of one browser's storage.
 */
function reviewEdits(): Plugin {
  return {
    name: 'review-edits',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__review/edits', (req, res) => {
        if (req.method === 'GET') {
          let body = '{}';
          try {
            body = readFileSync(REVIEW_EDITS, 'utf8');
          } catch {
            // No edits saved yet.
          }
          res.setHeader('Content-Type', 'application/json');
          res.end(body);
          return;
        }
        if (req.method === 'PUT') {
          // Decode once at the end: a letter like “ or — can be split between two chunks.
          const chunks: Buffer[] = [];
          req.on('data', (chunk: Buffer) => chunks.push(chunk));
          req.on('end', () => {
            try {
              const parsed: unknown = JSON.parse(Buffer.concat(chunks).toString('utf8'));
              mkdirSync(dirname(REVIEW_EDITS), { recursive: true });
              writeFileSync(REVIEW_EDITS, JSON.stringify(parsed, null, 2) + '\n', 'utf8');
              res.statusCode = 204;
            } catch {
              res.statusCode = 400;
            }
            res.end();
          });
          return;
        }
        res.statusCode = 405;
        res.end();
      });
    },
  };
}

export default defineConfig({
  // Relative base so the build works inside Capacitor's native WebView.
  base: './',
  plugins: [reviewEdits()],
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 2000, // Phaser is ~1.5 MB; it's bundled locally, not downloaded.
  },
  test: {
    include: ['tests/unit/**/*.test.ts'],
    environment: 'node',
    coverage: {
      include: ['src/core/**'],
      thresholds: { lines: 90, functions: 90, branches: 85, statements: 90 },
    },
  },
});
