/// <reference types="vitest/config" />
import { defineConfig, type Connect, type Plugin } from 'vite';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, relative, resolve } from 'node:path';
import { HIDDEN_BOOKS, leftOutBooks } from './src/core/content/hiddenBooks';
import { isLeftOut, lineClipBooks } from './src/core/content/leftOutFiles';

/**
 * The hidden books to include (VITE_INCLUDE_BOOKS, book codes separated by commas). A build leaves
 * them all out unless it asks; the dev server, the review page and the unit tests include them all.
 * Only a real environment variable counts, so a forgotten .env file can't release a book.
 */
function includeBooks(command: 'build' | 'serve'): string {
  const include =
    process.env.VITE_INCLUDE_BOOKS ?? (command === 'serve' ? HIDDEN_BOOKS.join(',') : '');
  leftOutBooks(include); // stops here on a name that isn't a hidden book
  return include;
}

/** A file as a path from the project's root, with forward slashes on Windows too. */
const fromRoot = (path: string) => relative(__dirname, path).replaceAll('\\', '/');

const filesIn = (dir: string) =>
  (readdirSync(resolve(__dirname, dir), { recursive: true }) as string[])
    .filter((name) => /\.\w+$/.test(name))
    .map((name) => fromRoot(resolve(__dirname, dir, name)));

const readJson = (file: string) => JSON.parse(readFileSync(resolve(__dirname, file), 'utf8'));

/** The files this build leaves out with its hidden books (src/core/content/leftOutFiles.ts). */
function leftOutFiles(include: string): Set<string> {
  const leftOut = leftOutBooks(include);
  const passages = filesIn('content/encounters').map((file) => {
    const { passage, questions } = readJson(file);
    return { book: passage.split(' ')[0], questions };
  });
  const clipBooks = lineClipBooks(readJson('src/assets/narration/lines.json'), passages);
  return new Set(
    [...filesIn('content'), ...filesIn('src/assets')].filter((file) =>
      isLeftOut(file, leftOut, clipBooks),
    ),
  );
}

/**
 * Builds only: keeps the files of the hidden books left out from being gathered, by excluding them
 * from every import.meta.glob before Vite expands it. Stops the build if one gets in another way.
 */
function leaveOutHiddenBooks(include: string): Plugin {
  const files = leftOutFiles(include);
  const excluded = [...files].map((file) => `'!/${file}'`).join(', ');
  return {
    name: 'leave-out-hidden-books',
    enforce: 'pre',
    transform(code, id) {
      if (files.size === 0 || id.includes('node_modules') || !code.includes('import.meta.glob'))
        return;
      // On one line, so that line numbers in errors stay right.
      return {
        code: code.replace(
          /(import\.meta\.glob(?:<[^(]*>)?\(\s*)('[^']*')/g,
          (_, call: string, pattern: string) => `${call}[${pattern}, ${excluded}]`,
        ),
        map: null,
      };
    },
    generateBundle() {
      const inside = [...this.getModuleIds()]
        .map((id) => fromRoot(id.replace(/\?.*$/, '')))
        .filter((file) => files.has(file));
      if (inside.length > 0)
        this.error(
          `${inside.length} files of a hidden book are in this build, such as ${inside[0]}`,
        );
    },
  };
}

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

/**
 * Local servers only (dev, and the preview the e2e tests use): hands out the foes' pixel guides for
 * `&guide=` (src/scenes/debug/guideFoes.ts), so that no build has to contain them.
 */
function guideArt(): Plugin {
  const serve = ({ middlewares }: { middlewares: Connect.Server }): void => {
    middlewares.use('/__guides', (req, res) => {
      const file = /^\/([a-z0-9-]+\.png)(?:\?|$)/.exec(req.url ?? '')?.[1];
      const path = file && resolve(__dirname, 'art/foe-guides', file);
      if (!path || !existsSync(path)) {
        res.statusCode = 404;
        res.end();
        return;
      }
      res.setHeader('Content-Type', 'image/png');
      res.setHeader('Cache-Control', 'no-cache');
      res.end(readFileSync(path));
    });
  };
  return { name: 'guide-art', configureServer: serve, configurePreviewServer: serve };
}

export default defineConfig(({ command }) => ({
  define: {
    'import.meta.env.VITE_INCLUDE_BOOKS': JSON.stringify(includeBooks(command)),
  },
  // Relative base so the build works inside Capacitor's native WebView.
  base: './',
  plugins: [
    command === 'build' && leaveOutHiddenBooks(includeBooks(command)),
    reviewEdits(),
    guideArt(),
  ],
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
}));
