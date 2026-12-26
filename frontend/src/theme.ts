import { createTheme } from '@mui/material/styles';

export const prekshaColors = {
  warmIvory: '#F2F1E9',
  pureWhite: '#FFFFFF',
  inkBlack: '#171717',
  dustyMauve: '#B58FB7',
  softLavender: '#E8DDE9',
  warmGrey: '#5D5C56',
  mutedGrey: '#77766F',
  sandBorder: '#E0DDD3',
  surfaceLow: '#EBE9E0',
  surfaceHigh: '#DFDDD2',
  sagePositive: '#3A6B47',
  sageTint: '#DCEAD9',
  terracottaWarn: '#B85335',
  terracottaTint: '#FBE6DF',
  terracottaDark: '#6E2B17',
} as const;

export const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: prekshaColors.inkBlack,
      contrastText: prekshaColors.pureWhite,
    },
    secondary: {
      main: prekshaColors.dustyMauve,
      light: prekshaColors.softLavender,
      contrastText: prekshaColors.inkBlack,
    },
    success: {
      main: prekshaColors.sagePositive,
      light: prekshaColors.sageTint,
      contrastText: prekshaColors.pureWhite,
    },
    warning: {
      main: prekshaColors.terracottaWarn,
      light: prekshaColors.terracottaTint,
      contrastText: prekshaColors.terracottaDark,
    },
    error: {
      main: prekshaColors.terracottaWarn,
      light: prekshaColors.terracottaTint,
      contrastText: prekshaColors.terracottaDark,
    },
    background: {
      default: prekshaColors.warmIvory,
      paper: prekshaColors.pureWhite,
    },
    text: {
      primary: prekshaColors.inkBlack,
      secondary: prekshaColors.warmGrey,
    },
    divider: prekshaColors.sandBorder,
  },
  typography: {
    fontFamily: '"Commissioner", "Noto Sans Devanagari", system-ui, sans-serif',
    h1: {
      fontFamily: '"Bricolage Grotesque", "Noto Sans Devanagari", sans-serif',
      fontWeight: 600,
      fontSize: '2.75rem',
      lineHeight: 1.12,
      letterSpacing: '-0.02em',
    },
    h2: {
      fontFamily: '"Bricolage Grotesque", "Noto Sans Devanagari", sans-serif',
      fontWeight: 600,
      fontSize: '2rem',
      lineHeight: 1.18,
      letterSpacing: '-0.015em',
    },
    h3: {
      fontFamily: '"Bricolage Grotesque", "Noto Sans Devanagari", sans-serif',
      fontWeight: 600,
      fontSize: '1.5rem',
      lineHeight: 1.25,
      letterSpacing: '-0.015em',
    },
    h4: {
      fontFamily: '"Bricolage Grotesque", "Noto Sans Devanagari", sans-serif',
      fontWeight: 600,
      fontSize: '1.25rem',
      lineHeight: 1.3,
      letterSpacing: '-0.01em',
    },
    subtitle1: {
      fontFamily: '"Commissioner", "Noto Sans Devanagari", sans-serif',
      fontWeight: 600,
      fontSize: '1rem',
    },
    subtitle2: {
      fontFamily: '"Commissioner", "Noto Sans Devanagari", sans-serif',
      fontWeight: 500,
      fontSize: '0.875rem',
    },
    body1: {
      fontSize: '0.9375rem',
      lineHeight: 1.55,
    },
    body2: {
      fontSize: '0.875rem',
      lineHeight: 1.5,
    },
    caption: {
      fontSize: '0.75rem',
      lineHeight: 1.4,
      color: prekshaColors.warmGrey,
    },
    button: {
      fontFamily: '"Commissioner", "Noto Sans Devanagari", sans-serif',
      fontWeight: 500,
      textTransform: 'none',
    },
  },
  shape: {
    borderRadius: 4,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: prekshaColors.warmIvory,
          color: prekshaColors.inkBlack,
          WebkitFontSmoothing: 'antialiased',
        },
        '.tabular': {
          fontVariantNumeric: 'tabular-nums',
        },
        '.mono': {
          fontFamily: '"Fira Code", monospace',
          fontVariantNumeric: 'tabular-nums',
        },
      },
    },
    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          borderRadius: 9999,
          paddingInline: 20,
          paddingBlock: 9,
          fontSize: '0.875rem',
          transition: 'all 120ms ease-out',
        },
        containedPrimary: {
          backgroundColor: prekshaColors.inkBlack,
          color: prekshaColors.pureWhite,
          '&:hover': {
            backgroundColor: '#2B2B29',
          },
        },
        outlined: {
          borderColor: prekshaColors.sandBorder,
          color: prekshaColors.inkBlack,
          backgroundColor: prekshaColors.pureWhite,
          '&:hover': {
            borderColor: prekshaColors.inkBlack,
            backgroundColor: prekshaColors.surfaceLow,
          },
        },
      },
    },
    MuiCard: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        root: {
          borderRadius: 20,
          border: `1px solid ${prekshaColors.sandBorder}`,
          backgroundImage: 'none',
        },
      },
    },
    MuiPaper: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        outlined: {
          borderColor: prekshaColors.sandBorder,
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 9999,
          fontWeight: 500,
          fontSize: '0.8125rem',
        },
      },
    },
    MuiSlider: {
      styleOverrides: {
        root: {
          color: prekshaColors.inkBlack,
          height: 6,
        },
        rail: {
          color: prekshaColors.surfaceHigh,
          opacity: 1,
        },
        thumb: {
          width: 18,
          height: 18,
          '&:hover, &.Mui-focusVisible': {
            boxShadow: `0 0 0 6px rgba(181, 143, 183, 0.28)`,
          },
        },
      },
    },
  },
});
