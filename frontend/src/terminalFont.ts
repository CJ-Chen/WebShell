export const TERMINAL_FONT_STORAGE_KEY = 'webshell.terminal.fontPreset'

export const terminalFontOptions = [
  { value: 'webshell', label: 'WebShell 内置' },
  { value: 'system', label: '系统兼容' },
  { value: 'macos', label: 'macOS' },
  { value: 'windows', label: 'Windows' },
  { value: 'linux', label: 'Linux' },
] as const

export type TerminalFontPreset = (typeof terminalFontOptions)[number]['value']

export const DEFAULT_TERMINAL_FONT_PRESET: TerminalFontPreset = 'webshell'

const fontFamilies: Record<TerminalFontPreset, string> = {
  webshell: "'WebShell Iosevka', 'WebShell Sarasa SC', 'Iosevka Term', 'Sarasa Term SC', 'Sarasa Gothic SC', 'SFMono-Regular', 'PingFang SC', 'Microsoft YaHei', monospace",
  system: "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace",
  macos: "'SFMono-Regular', Menlo, Monaco, 'PingFang SC', 'Hiragino Sans GB', monospace",
  windows: "'Cascadia Mono', Consolas, 'Microsoft YaHei', 'Microsoft YaHei UI', monospace",
  linux: "'DejaVu Sans Mono', 'Noto Sans Mono CJK SC', 'Noto Sans CJK SC', 'Liberation Mono', monospace",
}

export function parseStoredTerminalFontPreset(value: string | null): TerminalFontPreset {
  return terminalFontOptions.some((option) => option.value === value)
    ? value as TerminalFontPreset
    : DEFAULT_TERMINAL_FONT_PRESET
}

export function fontFamilyForPreset(preset: TerminalFontPreset): string {
  return fontFamilies[preset]
}

export function fontLabelForPreset(preset: TerminalFontPreset): string {
  return terminalFontOptions.find((option) => option.value === preset)?.label || preset
}

export function detectSystemTerminalFontPreset(userAgent: string): TerminalFontPreset {
  if (/Windows/i.test(userAgent)) return 'windows'
  if (/Macintosh|Mac OS|iPhone|iPad/i.test(userAgent)) return 'macos'
  if (/Linux|Android/i.test(userAgent)) return 'linux'
  return 'system'
}

export function fontLoadRequests(preset: TerminalFontPreset): Array<{ descriptor: string; sample: string }> {
  if (preset !== 'webshell') return []
  return [
    { descriptor: "13px 'WebShell Iosevka'", sample: 'WebShell 0123 ->' },
    { descriptor: "13px 'WebShell Sarasa SC'", sample: '终端中文测试' },
  ]
}

export function readTerminalFontPreset(storage: Pick<Storage, 'getItem'>): TerminalFontPreset {
  return parseStoredTerminalFontPreset(storage.getItem(TERMINAL_FONT_STORAGE_KEY))
}

export function saveTerminalFontPreset(
  storage: Pick<Storage, 'setItem'>,
  preset: TerminalFontPreset,
): void {
  storage.setItem(TERMINAL_FONT_STORAGE_KEY, preset)
}
