import { describe, it, expect, vi } from 'vitest';
import { random, randomInt, randomChoice } from './random';

describe('random()', () => {
  it('should return a value within [min, max)', () => {
    for (let i = 0; i < 100; i++) {
      const val = random(5, 10);
      expect(val).toBeGreaterThanOrEqual(5);
      expect(val).toBeLessThan(10);
    }
  });

  it('should return exactly min when Math.random() === 0', () => {
    vi.spyOn(Math, 'random').mockReturnValueOnce(0);
    expect(random(3, 7)).toBe(3);
    vi.restoreAllMocks();
  });

  it('should return a value close to max when Math.random() is near 1', () => {
    vi.spyOn(Math, 'random').mockReturnValueOnce(0.9999);
    const val = random(0, 10);
    expect(val).toBeCloseTo(9.999, 2);
    vi.restoreAllMocks();
  });

  it('should handle min === max (degenerate range)', () => {
    const val = random(5, 5);
    expect(val).toBe(5);
  });

  it('should handle negative range', () => {
    for (let i = 0; i < 50; i++) {
      const val = random(-10, -5);
      expect(val).toBeGreaterThanOrEqual(-10);
      expect(val).toBeLessThan(-5);
    }
  });
});

describe('randomInt()', () => {
  it('should return an integer within [min, max] inclusive', () => {
    const results = new Set<number>();
    for (let i = 0; i < 200; i++) {
      const val = randomInt(1, 5);
      expect(val).toBeGreaterThanOrEqual(1);
      expect(val).toBeLessThanOrEqual(5);
      expect(Number.isInteger(val)).toBe(true);
      results.add(val);
    }
    // All 5 values should appear with enough iterations
    expect(results.size).toBe(5);
  });

  it('should return min when Math.random() === 0', () => {
    vi.spyOn(Math, 'random').mockReturnValueOnce(0);
    expect(randomInt(3, 8)).toBe(3);
    vi.restoreAllMocks();
  });

  it('should return max when Math.random() is close to 1', () => {
    vi.spyOn(Math, 'random').mockReturnValueOnce(0.9999);
    expect(randomInt(1, 10)).toBe(10);
    vi.restoreAllMocks();
  });

  it('should return min when min === max', () => {
    expect(randomInt(7, 7)).toBe(7);
  });
});

describe('randomChoice()', () => {
  it('should return an element from the array', () => {
    const arr = ['a', 'b', 'c', 'd'];
    for (let i = 0; i < 50; i++) {
      expect(arr).toContain(randomChoice(arr));
    }
  });

  it('should return the only element for a single-item array', () => {
    expect(randomChoice([42])).toBe(42);
  });

  it('should return the first element when Math.random() === 0', () => {
    vi.spyOn(Math, 'random').mockReturnValueOnce(0);
    expect(randomChoice(['first', 'second', 'third'])).toBe('first');
    vi.restoreAllMocks();
  });

  it('should work with arrays of objects', () => {
    const items = [{ id: 1 }, { id: 2 }, { id: 3 }];
    const choice = randomChoice(items);
    expect(items).toContain(choice);
  });
});
