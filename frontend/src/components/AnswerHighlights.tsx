import { Box, Typography } from '@mui/material';
import type { ConversationResponse } from '../api/conversation';
import i18n from '../i18n';
import { answerHighlights } from '../utils/answerPresentation';
import { FinancialText } from './FinancialText';

export function AnswerHighlights({ response }: { response?: ConversationResponse }) {
  const highlights = answerHighlights(response);
  if (!highlights.length) return null;
  const locale = response?.language?.split('-')[0] ?? 'en';
  const language = locale === 'hi' && response?.script_style === 'romanized' ? 'hinglish' : locale;
  const heading = i18n.getFixedT(language)('answer.highlights');
  return <Box component="section" aria-label={heading} sx={{ mt: 1.5, pt: 1.5,
    borderTop: '1px solid', borderColor: 'divider', minWidth: 0 }}>
    <Typography variant="body2" sx={{ fontWeight: 600, mb: .5 }}>{heading}</Typography>
    <Box component="ul" sx={{ m: 0, pl: 2.5 }}>
      {highlights.map((highlight, index) => <Typography component="li" variant="body2" key={index}
        sx={{ lineHeight: 1.6, overflowWrap: 'anywhere', '& strong': { fontWeight: 600 } }}>
        <FinancialText text={highlight} />
      </Typography>)}
    </Box>
  </Box>;
}
