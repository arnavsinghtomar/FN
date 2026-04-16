// UI Kit — root barrel export
// Components
export * from './components/ui';
export * from './components/layout';
export * from './components/patterns';

// Theme
export { ThemeProvider, useTheme } from './theme/ThemeProvider';
export type { ThemePreference, EffectiveTheme } from './theme/ThemeProvider';

// Utilities
export { cn } from './lib/cn';
