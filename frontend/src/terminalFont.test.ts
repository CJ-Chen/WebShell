import { describe, expect, it } from 'vitest'

import {
  DEFAULT_TERMINAL_FONT_PRESET,
  fontFamilyForPreset,
  parseStoredTerminalFontPreset,
  terminalFontOptions,
} from './terminalFont'

describe('terminal font presets', () => {
  it('falls back to the default for unknown stored values', () => {
    expect(parseStoredTerminalFontPreset(null)).toBe(DEFAULT_TERMINAL_FONT_PRESET)
    expect(parseStoredTerminalFontPreset('not-a-preset')).toBe(DEFAULT_TERMINAL_FONT_PRESET)
  })

  it('keeps valid stored presets', () => {
    expect(parseStoredTerminalFontPreset('system')).toBe('system')
    expect(parseStoredTerminalFontPreset('webshell')).toBe('webshell')
  })

  it('provides a no-webfont compatibility preset', () => {
    const family = fontFamilyForPreset('system')
    expect(family).not.toContain('WebShell Iosevka')
    expect(family).not.toContain('WebShell Sarasa SC')
    expect(family).toContain('monospace')
  })

  it('exposes selectable labels for every preset', () => {
    expect(terminalFontOptions.map((option) => option.value)).toEqual([
      'webshell',
      'system',
      'macos',
      'windows',
      'linux',
    ])
  })
})
