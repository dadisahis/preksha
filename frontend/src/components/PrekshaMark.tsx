import { Box } from '@mui/material';
import { prekshaColors } from '@/theme';

export function BrandMark() {
  return (
    <Box
      component="svg"
      viewBox="0 0 36 36"
      aria-hidden="true"
      sx={{ width: 28, height: 28, display: 'block', flexShrink: 0 }}
    >
      <circle cx="18" cy="18" r="16" fill={prekshaColors.dustyMauve} stroke={prekshaColors.inkBlack} strokeWidth="1" />
      <path
        d="M18 2a16 16 0 0 1 0 32 8 8 0 0 1 0-16 8 8 0 0 0 0-16Z"
        fill={prekshaColors.inkBlack}
      />
      <circle cx="18" cy="10" r="3" fill={prekshaColors.warmIvory} />
      <circle cx="18" cy="10" r="1.4" fill={prekshaColors.inkBlack} />
      <circle cx="18" cy="26" r="3" fill={prekshaColors.warmIvory} />
      <circle cx="18" cy="26" r="1.4" fill={prekshaColors.inkBlack} />
    </Box>
  );
}

export function PrekshaEyeIllustration() {
  return (
    <Box
      component="svg"
      viewBox="0 0 140 86"
      aria-hidden="true"
      sx={{ width: { xs: 96, md: 124 }, height: 'auto', display: 'block', mx: 'auto' }}
    >
      {/* Eyelashes */}
      <line x1="70" y1="6" x2="70" y2="20" stroke={prekshaColors.inkBlack} strokeWidth="2.5" strokeLinecap="round" />
      <line x1="42" y1="12" x2="49" y2="25" stroke={prekshaColors.inkBlack} strokeWidth="2.5" strokeLinecap="round" />
      <line x1="98" y1="12" x2="91" y2="25" stroke={prekshaColors.inkBlack} strokeWidth="2.5" strokeLinecap="round" />
      <line x1="18" y1="26" x2="29" y2="36" stroke={prekshaColors.inkBlack} strokeWidth="2.5" strokeLinecap="round" />
      <line x1="122" y1="26" x2="111" y2="36" stroke={prekshaColors.inkBlack} strokeWidth="2.5" strokeLinecap="round" />
      {/* Eye shape */}
      <path
        d="M12 52 C32 22, 108 22, 128 52 C108 82, 32 82, 12 52 Z"
        fill="#EFE6F3"
        stroke={prekshaColors.inkBlack}
        strokeWidth="2.5"
        strokeLinejoin="round"
      />
      {/* Iris */}
      <circle
        cx="70"
        cy="52"
        r="19"
        fill={prekshaColors.dustyMauve}
        stroke={prekshaColors.inkBlack}
        strokeWidth="2.2"
      />
      {/* Pupil */}
      <circle cx="70" cy="52" r="9" fill={prekshaColors.inkBlack} />
      <circle cx="65" cy="47" r="3" fill={prekshaColors.pureWhite} />
    </Box>
  );
}

export function HeroDoodles() {
  return (
    <>
      {/* Left doodles */}
      <Box
        component="svg"
        viewBox="0 0 260 280"
        aria-hidden="true"
        sx={{
          display: { xs: 'none', lg: 'block' },
          position: 'absolute',
          left: 16,
          top: -8,
          width: 240,
          height: 'auto',
          pointerEvents: 'none',
          opacity: 0.9,
        }}
      >
        {/* Rupee coin */}
        <g transform="translate(20, 12) rotate(-10)">
          <circle cx="28" cy="28" r="24" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <circle cx="28" cy="28" r="18" fill="none" stroke={prekshaColors.sandBorder} strokeWidth="1.5" />
          <text x="28" y="36" textAnchor="middle" fontSize="22" fontWeight="500" fill={prekshaColors.inkBlack} fontFamily="Commissioner, sans-serif">₹</text>
        </g>
        {/* Grid / notes tile */}
        <g transform="translate(152, 10) rotate(12)">
          <rect x="0" y="0" width="44" height="44" rx="8" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="8" y="8" width="11" height="11" rx="2" fill={prekshaColors.softLavender} />
          <rect x="24" y="8" width="11" height="11" rx="2" fill={prekshaColors.inkBlack} />
          <rect x="8" y="24" width="11" height="11" rx="2" fill={prekshaColors.inkBlack} />
          <rect x="24" y="24" width="11" height="11" rx="2" fill={prekshaColors.softLavender} />
        </g>
        {/* Open ledger */}
        <g transform="translate(46, 100) rotate(-14)">
          <rect x="0" y="0" width="66" height="46" rx="5" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <line x1="33" y1="0" x2="33" y2="46" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <line x1="8" y1="13" x2="26" y2="13" stroke={prekshaColors.dustyMauve} strokeWidth="2" />
          <line x1="8" y1="22" x2="24" y2="22" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <line x1="8" y1="31" x2="26" y2="31" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <line x1="40" y1="13" x2="58" y2="13" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <line x1="40" y1="22" x2="56" y2="22" stroke={prekshaColors.dustyMauve} strokeWidth="2" />
          <line x1="40" y1="31" x2="58" y2="31" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
        </g>
        {/* Wallet */}
        <g transform="translate(132, 118) rotate(-8)">
          <rect x="0" y="6" width="54" height="38" rx="8" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <path d="M36 20 h18 v12 h-18 a6 6 0 0 1 0 -12 Z" fill={prekshaColors.softLavender} stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <circle cx="42" cy="26" r="2.5" fill={prekshaColors.inkBlack} />
        </g>
        {/* Savings jar */}
        <g transform="translate(18, 190) rotate(-6)">
          <rect x="12" y="0" width="32" height="8" rx="2" fill={prekshaColors.inkBlack} />
          <rect x="4" y="8" width="48" height="58" rx="14" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="6" y="34" width="44" height="30" rx="11" fill={prekshaColors.softLavender} />
          <line x1="20" y1="22" x2="36" y2="22" stroke={prekshaColors.inkBlack} strokeWidth="1.8" strokeLinecap="round" />
        </g>
        {/* Calculator */}
        <g transform="translate(106, 200) rotate(14)">
          <rect x="0" y="0" width="42" height="56" rx="8" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="7" y="7" width="28" height="12" rx="3" fill={prekshaColors.softLavender} stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <circle cx="12" cy="29" r="2.5" fill={prekshaColors.inkBlack} />
          <circle cx="21" cy="29" r="2.5" fill={prekshaColors.inkBlack} />
          <circle cx="30" cy="29" r="2.5" fill={prekshaColors.inkBlack} />
          <circle cx="12" cy="39" r="2.5" fill={prekshaColors.inkBlack} />
          <circle cx="21" cy="39" r="2.5" fill={prekshaColors.inkBlack} />
          <circle cx="30" cy="39" r="2.5" fill={prekshaColors.dustyMauve} />
          <circle cx="12" cy="48" r="2.5" fill={prekshaColors.inkBlack} />
          <rect x="19" y="45.5" width="13" height="5" rx="2.5" fill={prekshaColors.inkBlack} />
        </g>
      </Box>

      {/* Right doodles */}
      <Box
        component="svg"
        viewBox="0 0 260 280"
        aria-hidden="true"
        sx={{
          display: { xs: 'none', lg: 'block' },
          position: 'absolute',
          right: 16,
          top: -8,
          width: 240,
          height: 'auto',
          pointerEvents: 'none',
          opacity: 0.9,
        }}
      >
        {/* Trend bars */}
        <g transform="translate(36, 12)">
          <line x1="10" y1="6" x2="10" y2="52" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <rect x="4" y="18" width="12" height="22" rx="2" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <line x1="28" y1="14" x2="28" y2="54" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <rect x="22" y="24" width="12" height="16" rx="2" fill={prekshaColors.softLavender} stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <line x1="46" y1="2" x2="46" y2="46" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <rect x="40" y="10" width="12" height="24" rx="2" fill={prekshaColors.inkBlack} />
        </g>
        {/* Mini chart card */}
        <g transform="translate(132, 8) rotate(12)">
          <rect x="0" y="0" width="60" height="52" rx="8" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="10" y="26" width="9" height="16" rx="2" fill={prekshaColors.softLavender} stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <rect x="25" y="18" width="9" height="24" rx="2" fill={prekshaColors.dustyMauve} stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <rect x="40" y="10" width="9" height="32" rx="2" fill={prekshaColors.inkBlack} />
        </g>
        {/* Card */}
        <g transform="translate(122, 92) rotate(12)">
          <rect x="0" y="0" width="84" height="52" rx="9" fill="#EFE6F3" stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="0" y="12" width="84" height="10" fill={prekshaColors.dustyMauve} />
          <rect x="12" y="32" width="24" height="8" rx="2" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
        </g>
        {/* Coffee cup */}
        <g transform="translate(30, 108) rotate(-14)">
          <rect x="4" y="10" width="32" height="44" rx="4" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="2" y="4" width="36" height="8" rx="3" fill={prekshaColors.softLavender} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <rect x="4" y="24" width="32" height="14" fill={prekshaColors.dustyMauve} stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
        </g>
        {/* Receipt */}
        <g transform="translate(52, 186) rotate(8)">
          <path d="M0 4 h44 v56 l-7-5 -7 5 -8-5 -8 5 -7-5 -7 5 Z" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" strokeLinejoin="round" />
          <line x1="8" y1="16" x2="36" y2="16" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <line x1="8" y1="26" x2="30" y2="26" stroke={prekshaColors.dustyMauve} strokeWidth="2" />
          <line x1="8" y1="36" x2="36" y2="36" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
          <line x1="8" y1="45" x2="26" y2="45" stroke={prekshaColors.inkBlack} strokeWidth="1.5" />
        </g>
        {/* Calendar */}
        <g transform="translate(150, 178) rotate(12)">
          <rect x="0" y="6" width="58" height="52" rx="8" fill={prekshaColors.pureWhite} stroke={prekshaColors.inkBlack} strokeWidth="2" />
          <line x1="0" y1="22" x2="58" y2="22" stroke={prekshaColors.inkBlack} strokeWidth="1.8" />
          <rect x="12" y="0" width="6" height="12" rx="3" fill={prekshaColors.inkBlack} />
          <rect x="40" y="0" width="6" height="12" rx="3" fill={prekshaColors.inkBlack} />
          <rect x="12" y="30" width="12" height="10" rx="2" fill={prekshaColors.softLavender} />
          <rect x="30" y="30" width="12" height="10" rx="2" fill={prekshaColors.inkBlack} />
        </g>
      </Box>
    </>
  );
}
