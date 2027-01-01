import { defineConfig, devices } from '@playwright/test';

// E2E_PORT picks another port when 4173 is taken.
const PORT = Number(process.env.E2E_PORT ?? 4173);

export default defineConfig({
  testDir: 'tests/e2e',
  fullyParallel: true,
  // Each test renders WebGL in software; more workers starve the CPU and timing-based tests
  // (orbs live 4 s) start missing. Real phones aren't starved like this. In CI each test gets a
  // runner's CPUs to itself, and the suite is split over runners instead (.github/workflows/ci.yml).
  workers: process.env.CI ? 1 : 3,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['github'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: `http://localhost:${PORT}`,
    // Recording shares the CPU with the game and makes each test command 3–4× slower, so CI
    // records only the retry of a failed test (and a screenshot of the first failure).
    trace: process.env.CI ? 'on-first-retry' : 'retain-on-failure',
    video: process.env.CI ? 'on-first-retry' : 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    // Mobile-first: phone landscape on both browser engines used by our native WebViews.
    { name: 'iphone-landscape', use: { ...devices['iPhone 13 landscape'] } },
    {
      name: 'android-landscape',
      // --mute-audio: tests read cues from window.__TEST__.sounds, so nothing needs to be audible.
      // --webgl-antialiasing-mode=none: 4× MSAA in software nearly halves the frame rate of the
      // full-screen backdrops, and no test compares pixels.
      use: {
        ...devices['Pixel 7 landscape'],
        launchOptions: { args: ['--mute-audio', '--webgl-antialiasing-mode=none'] },
      },
    },
  ],
  webServer: {
    // Production build with test hooks and the Gospel of John (store builds have neither). The
    // variables go through `env` (not `VAR=1 cmd`) so the command also runs in Windows shells.
    command: `npx vite build && npx vite preview --port ${PORT} --strictPort`,
    env: { VITE_TEST_HOOKS: 'true', VITE_INCLUDE_BOOKS: 'JHN' },
    port: PORT,
    // Always build and serve this checkout: reusing a server already on the port would test
    // whatever build it happens to serve.
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
