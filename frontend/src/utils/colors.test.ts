import { describe, it, expect } from 'vitest';
import { hexToRgb, interpolateColor } from './colors';

describe('hexToRgb()', () => {
  it('should parse a standard 6-digit hex color (with #)', () => {
    const result = hexToRgb('#ff0000');
    expect(result).toEqual({ r: 255, g: 0, b: 0 });
  });

  it('should parse a 6-digit hex color without leading #', () => {
    const result = hexToRgb('00ff00');
    expect(result).toEqual({ r: 0, g: 255, b: 0 });
  });

  it('should parse mixed-case hex correctly', () => {
    const result = hexToRgb('#1A2B3C');
    expect(result).toEqual({ r: 26, g: 43, b: 60 });
  });

  it('should parse black (#000000)', () => {
    expect(hexToRgb('#000000')).toEqual({ r: 0, g: 0, b: 0 });
  });

  it('should parse white (#ffffff)', () => {
    expect(hexToRgb('#ffffff')).toEqual({ r: 255, g: 255, b: 255 });
  });

  it('should return null for an invalid hex string', () => {
    expect(hexToRgb('not-a-color')).toBeNull();
  });

  it('should return null for a 3-digit hex shorthand (not supported)', () => {
    expect(hexToRgb('#fff')).toBeNull();
  });

  it('should return null for empty string', () => {
    expect(hexToRgb('')).toBeNull();
  });
});

describe('interpolateColor()', () => {
  it('should return the first color at factor 0', () => {
    const result = interpolateColor('#000000', '#ffffff', 0);
    expect(result).toBe('rgb(0, 0, 0)');
  });

  it('should return the second color at factor 1', () => {
    const result = interpolateColor('#000000', '#ffffff', 1);
    expect(result).toBe('rgb(255, 255, 255)');
  });

  it('should return the midpoint color at factor 0.5', () => {
    const result = interpolateColor('#000000', '#ffffff', 0.5);
    expect(result).toBe('rgb(128, 128, 128)');
  });

  it('should interpolate between two distinct colors', () => {
    // red (#ff0000) → blue (#0000ff) at 0.5 → rgb(128, 0, 128)
    const result = interpolateColor('#ff0000', '#0000ff', 0.5);
    expect(result).toBe('rgb(128, 0, 128)');
  });

  it('should return color1 string when color1 is invalid', () => {
    const result = interpolateColor('bad-color', '#ffffff', 0.5);
    expect(result).toBe('bad-color');
  });

  it('should return color1 string when color2 is invalid', () => {
    const result = interpolateColor('#000000', 'also-bad', 0.5);
    expect(result).toBe('#000000');
  });

  it('should produce a valid rgb() string format', () => {
    const result = interpolateColor('#123456', '#abcdef', 0.3);
    expect(result).toMatch(/^rgb\(\d+, \d+, \d+\)$/);
  });
});
