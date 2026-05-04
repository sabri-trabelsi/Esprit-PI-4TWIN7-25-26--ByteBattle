import { describe, it, expect } from 'vitest';
import { easing } from './easing';

// Helper: check boundary values for every easing function
const EASING_FNS = Object.keys(easing) as (keyof typeof easing)[];

describe('easing', () => {
  describe('boundary conditions (all functions)', () => {
    EASING_FNS.forEach((name) => {
      it(`${name}: easing(0) should equal 0`, () => {
        expect(easing[name](0)).toBeCloseTo(0, 10);
      });

      it(`${name}: easing(1) should equal 1`, () => {
        expect(easing[name](1)).toBeCloseTo(1, 10);
      });
    });
  });

  describe('linear', () => {
    it('should return t unchanged', () => {
      expect(easing.linear(0.25)).toBe(0.25);
      expect(easing.linear(0.75)).toBe(0.75);
      expect(easing.linear(0.5)).toBe(0.5);
    });
  });

  describe('easeInQuad', () => {
    it('should return t² (slow start)', () => {
      expect(easing.easeInQuad(0.5)).toBeCloseTo(0.25);
    });

    it('should be slower than linear at t=0.5', () => {
      expect(easing.easeInQuad(0.5)).toBeLessThan(easing.linear(0.5));
    });
  });

  describe('easeOutQuad', () => {
    it('should be faster than linear at t=0.5', () => {
      expect(easing.easeOutQuad(0.5)).toBeGreaterThan(easing.linear(0.5));
    });

    it('should return t*(2-t)', () => {
      expect(easing.easeOutQuad(0.5)).toBeCloseTo(0.5 * (2 - 0.5));
    });
  });

  describe('easeInOutQuad', () => {
    it('should be symmetric around t=0.5', () => {
      const v1 = easing.easeInOutQuad(0.25);
      const v2 = 1 - easing.easeInOutQuad(0.75);
      expect(v1).toBeCloseTo(v2, 10);
    });

    it('should pass through 0.5 at t=0.5', () => {
      expect(easing.easeInOutQuad(0.5)).toBeCloseTo(0.5);
    });

    it('should use easeIn branch for t < 0.5', () => {
      expect(easing.easeInOutQuad(0.25)).toBeCloseTo(2 * 0.25 * 0.25);
    });
  });

  describe('easeInCubic', () => {
    it('should return t³', () => {
      expect(easing.easeInCubic(0.5)).toBeCloseTo(0.125);
    });

    it('should be even slower than easeInQuad at t=0.5', () => {
      expect(easing.easeInCubic(0.5)).toBeLessThan(easing.easeInQuad(0.5));
    });
  });

  describe('easeOutCubic', () => {
    it('should approach 1 faster than easeOutQuad', () => {
      expect(easing.easeOutCubic(0.5)).toBeGreaterThan(easing.easeOutQuad(0.5));
    });
  });

  describe('easeInOutCubic', () => {
    it('should pass through 0.5 at t=0.5', () => {
      expect(easing.easeInOutCubic(0.5)).toBeCloseTo(0.5);
    });

    it('should be symmetric: f(t) = 1 - f(1-t)', () => {
      const t = 0.3;
      expect(easing.easeInOutCubic(t)).toBeCloseTo(1 - easing.easeInOutCubic(1 - t), 10);
    });
  });

  describe('easeOutExpo', () => {
    it('should return 1 exactly at t=1', () => {
      expect(easing.easeOutExpo(1)).toBe(1);
    });

    it('should be very close to 1 as t approaches 1', () => {
      expect(easing.easeOutExpo(0.9)).toBeGreaterThan(0.99);
    });

    it('should start slow at small t values', () => {
      expect(easing.easeOutExpo(0.1)).toBeCloseTo(1 - Math.pow(2, -1), 5);
    });
  });

  describe('monotonicity (output increases with t)', () => {
    const tValues = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0];

    EASING_FNS.forEach((name) => {
      it(`${name} should be non-decreasing across [0, 1]`, () => {
        for (let i = 0; i < tValues.length - 1; i++) {
          const a = easing[name](tValues[i]);
          const b = easing[name](tValues[i + 1]);
          expect(b).toBeGreaterThanOrEqual(a - 1e-10); // allow tiny float rounding
        }
      });
    });
  });
});
