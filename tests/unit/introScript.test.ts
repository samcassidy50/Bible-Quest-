import { describe, expect, it } from 'vitest';
import {
  INTRO_CUES,
  INTRO_FOES,
  INTRO_STEPS,
  INTRO_VERSE,
  introLine,
} from '../../src/core/intro/introScript';
import { FOE_SPRITES } from '../../src/core/content/schema';
import { loadSave, markIntroSeen, newSave } from '../../src/core/progress/progress';

describe('Intro script', () => {
  it('opens with the angel arriving and ends with a farewell line', () => {
    const first = INTRO_STEPS[0]!;
    expect(first.kind === 'say' && first.cue).toBe('arrive');
    expect(INTRO_STEPS.at(-1)!.kind).toBe('say');
  });

  it('uses every cue exactly once, in the order the script describes', () => {
    const cues = INTRO_STEPS.flatMap((s) => (s.kind === 'say' && s.cue ? [s.cue] : []));
    expect(cues).toEqual([...INTRO_CUES]);
  });

  it('has the player gather energy, fall and pray, then answer a question, in that order', () => {
    const kinds = INTRO_STEPS.map((s) => s.kind).filter((k) => k !== 'say');
    expect(kinds).toEqual(['orbs', 'pray', 'question']);
    const at = (cue: string) => INTRO_STEPS.findIndex((s) => s.kind === 'say' && s.cue === cue);
    const pray = INTRO_STEPS.findIndex((s) => s.kind === 'pray');
    const question = INTRO_STEPS.findIndex((s) => s.kind === 'question');
    // A foe knocks the hero down before the prayer; only one foe is left when they rise.
    expect(at('foes')).toBeLessThan(at('attack'));
    expect(at('attack')).toBeLessThan(pray);
    expect(at('thin')).toBe(pray + 1);
    // The answer powers the strike on the last foe, and then the sky clears.
    expect(question).toBeGreaterThan(at('thin'));
    expect(at('clear')).toBe(question + 1);
  });

  it('asks a question the verse in the sky answers', () => {
    const q = INTRO_STEPS.find((s) => s.kind === 'question');
    expect(q?.kind).toBe('question');
    if (q?.kind !== 'question') return;
    expect(q.choices.length).toBeGreaterThanOrEqual(2);
    const right = q.choices[q.answerIndex]!;
    expect(INTRO_VERSE.text.toLowerCase()).toContain(right.toLowerCase());
    for (const [i, c] of q.choices.entries()) {
      if (i !== q.answerIndex)
        expect(INTRO_VERSE.text.toLowerCase()).not.toContain(c.toLowerCase());
    }
  });

  it('keeps every line short enough for one speech bubble', () => {
    for (const step of INTRO_STEPS) {
      const line = introLine(step);
      if (line === null) continue;
      expect(line.trim()).toBe(line);
      expect(line.length).toBeLessThanOrEqual(160);
    }
    expect(introLine({ kind: 'pray' })).toBeNull();
    expect(introLine({ kind: 'orbs', count: 3 })).toBeNull();
  });

  it('gathers a few orbs and shows foes that have sprite art', () => {
    const orbs = INTRO_STEPS.find((s) => s.kind === 'orbs');
    expect(orbs?.kind === 'orbs' && orbs.count).toBe(3);
    for (const id of INTRO_FOES) expect(FOE_SPRITES).toContain(id);
  });
});

describe('Intro seen flag', () => {
  it('starts unseen, is marked once, and survives a save round trip', () => {
    const save = newSave();
    expect(save.introSeen).toBe(false);
    const seen = markIntroSeen(save);
    expect(seen.introSeen).toBe(true);
    expect(markIntroSeen(seen)).toBe(seen);
    expect(loadSave(JSON.stringify(seen)).introSeen).toBe(true);
  });

  it('treats saves from before the intro as unseen', () => {
    const old: Record<string, unknown> = { ...newSave() };
    delete old['introSeen'];
    expect(loadSave(JSON.stringify(old)).introSeen).toBe(false);
  });
});
