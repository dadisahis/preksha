import { useEffect, useState } from 'react';
import { Box, Typography, useMediaQuery } from '@mui/material';

const TITLES = [
  ['en', 'Ask Preksha'], ['hi', 'प्रेक्षा से पूछें'], ['bn', 'প্রেক্ষাকে জিজ্ঞাসা করুন'],
  ['gu', 'પ્રેક્ષાને પૂછો'], ['kn', 'ಪ್ರೇಕ್ಷಾಗೆ ಕೇಳಿ'], ['ml', 'പ്രേക്ഷയോട് ചോദിക്കൂ'],
  ['mr', 'प्रेक्षाला विचारा'], ['or', 'ପ୍ରେକ୍ଷାକୁ ପଚାରନ୍ତୁ'],
  ['pa', 'ਪ੍ਰੇਕਸ਼ਾ ਨੂੰ ਪੁੱਛੋ'], ['ta', 'பிரேக்ஷாவிடம் கேளுங்கள்'],
  ['te', 'ప్రేక్షను అడగండి'], ['hi-Latn', 'Preksha se poochho'],
] as const;

const segmenter = new Intl.Segmenter('en', { granularity: 'grapheme' });
const words = TITLES.map(([, title]) => [...segmenter.segment(title)].map(part => part.segment));

/** Visual animation only: assistive technology gets one stable heading. */
export function WelcomeTitle() {
  const reducedMotion = useMediaQuery('(prefers-reduced-motion: reduce)');
  const [frame, setFrame] = useState({ language: 0, length: words[0].length, deleting: false });
  useEffect(() => {
    if (reducedMotion) return;
    const word = words[frame.language];
    const complete = frame.length === word.length && !frame.deleting;
    const empty = frame.length === 0 && frame.deleting;
    const timeout = window.setTimeout(() => {
      if (complete) setFrame({ ...frame, deleting: true });
      else if (empty) setFrame({ language: (frame.language + 1) % words.length, length: 0, deleting: false });
      else setFrame({ ...frame, length: frame.length + (frame.deleting ? -1 : 1) });
    }, complete ? 2300 : empty ? 300 : frame.deleting ? 55 : 105);
    return () => window.clearTimeout(timeout);
  }, [frame, reducedMotion]);

  return <Typography component="h1" variant="h1" aria-label="Ask Preksha"
    sx={{ minHeight: { xs: 100, sm: 76 }, width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontSize: { xs: 30, sm: 38 }, lineHeight: 1.45, fontWeight: 700, letterSpacing: '-.6px' }}>
    <Box component="span" aria-hidden="true" lang={reducedMotion ? 'en' : TITLES[frame.language][0]}>
      {reducedMotion ? TITLES[0][1] : words[frame.language].slice(0, frame.length).join('')}
      {!reducedMotion && <Box component="span" sx={{ display: 'inline-block', height: '.85em', borderRight: '2px solid',
        borderColor: 'primary.main', ml: .25, verticalAlign: '-.06em', animation: 'welcomeCursor 1s step-end infinite',
        '@keyframes welcomeCursor': { '50%': { opacity: 0 } } }} />}
    </Box>
  </Typography>;
}
