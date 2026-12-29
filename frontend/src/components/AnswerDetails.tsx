import { useId, useState } from 'react';
import type { ReactNode } from 'react';
import { Box, Button, Collapse, Stack, Typography } from '@mui/material';
import AutoAwesomeRounded from '@mui/icons-material/AutoAwesomeRounded';
import CheckCircleOutlineRounded from '@mui/icons-material/CheckCircleOutlineRounded';
import InfoOutlined from '@mui/icons-material/InfoOutlined';
import KeyboardArrowDownRounded from '@mui/icons-material/KeyboardArrowDownRounded';
import FactCheckOutlined from '@mui/icons-material/FactCheckOutlined';
import NorthEastRounded from '@mui/icons-material/NorthEastRounded';
import type { ConversationResponse, FollowUp } from '@/api/conversation';
import { prekshaColors as colors } from '@/theme';

const showConfidence = false;

const levels = {
  high: ['High confidence', colors.sagePositive, colors.sageTint],
  moderate: ['Moderate confidence', '#64456A', colors.softLavender],
  low: ['Low confidence', colors.terracottaDark, colors.terracottaTint],
  insufficient: ['Insufficient data', colors.warmGrey, colors.warmIvory],
};

export function AnswerHeading({ response, action }: { response?: ConversationResponse; action?: ReactNode }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  const confidence = showConfidence ? response?.confidence : undefined;
  const verification = response?.verification;
  const badge = confidence && levels[confidence.level];
  const toggle = () => setOpen(value => !value);
  return <>
    <Stack direction="row" gap={0.75} alignItems="center" mb={1} flexWrap="wrap">
      <AutoAwesomeRounded sx={{ fontSize: 15, color: colors.dustyMauve }} />
      <Typography variant="caption" fontWeight={600}>Preksha</Typography>
      {verification && <Button size="small" aria-expanded={open} aria-controls={id} onClick={toggle}
        startIcon={<FactCheckOutlined />} endIcon={<KeyboardArrowDownRounded sx={{ transform: open ? 'rotate(180deg)' : undefined }} />}
        sx={{ minWidth: 0, px: 1, py: 0.25, color: 'text.secondary', fontSize: 12,
          '& .MuiButton-startIcon, & .MuiButton-endIcon': { mx: 0.4 }, '& .MuiButton-icon > svg': { fontSize: 15 } }}>
        What Preksha checked
      </Button>}
      {badge && confidence && verification && <Button size="small" onClick={toggle}
        aria-expanded={open} aria-controls={id}
        sx={{ ml: 'auto', bgcolor: badge[2], color: badge[1], borderRadius: 20, px: 1.25, py: 0.35,
          fontSize: 11, fontWeight: 600, gap: 0.7, '&:hover': { bgcolor: badge[2], filter: 'brightness(.97)' } }}>
        <Box component="span" sx={{ width: 6, height: 6, borderRadius: '50%', bgcolor: 'currentColor' }} />
        {badge[0]}{confidence.level !== 'insufficient' && ' · ' + confidence.score + '/4'}
      </Button>}
      {action && <Box sx={{ ml: 'auto' }}>{action}</Box>}
    </Stack>
    {verification && <Collapse in={open} id={id}>
      <Stack spacing={1.2} sx={{ bgcolor: colors.canvasTint, borderRadius: 2.5, p: 1.5, mb: 1.5 }}>
        {verification.steps.map(step => <Box key={step.key} sx={{ display: 'grid',
          gridTemplateColumns: { xs: '16px 1fr', sm: '16px auto 1fr' }, columnGap: 1, alignItems: 'start' }}>
          {step.status === 'completed'
            ? <CheckCircleOutlineRounded sx={{ fontSize: 16, mt: 0.2, color: colors.sagePositive }} />
            : <InfoOutlined sx={{ fontSize: 16, mt: 0.2, color: colors.terracottaWarn }} />}
          <Typography variant="caption" fontWeight={600}>{step.label}</Typography>
          <Typography variant="caption" color="text.secondary" sx={{ gridColumn: { xs: 2, sm: 3 },
            textAlign: { sm: 'right' }, fontVariantNumeric: 'tabular-nums', overflowWrap: 'anywhere' }}>{step.detail}</Typography>
        </Box>)}
        {confidence && <Box sx={{ borderTop: '1px solid', borderColor: 'divider', pt: 1 }}>
          <Typography variant="caption" fontWeight={600} display="block">Evidence score</Typography>
          <Typography variant="caption" display="block">{confidence.reasons.join(' · ')}</Typography>
          {confidence.level !== 'insufficient' && <Typography variant="caption" color="text.secondary">
            One point per check passed. This score describes the available evidence.</Typography>}
        </Box>}
        <Box>
          <Typography variant="caption" fontWeight={600}>Assumptions and limits</Typography>
          {verification.assumptions.map(line => <Typography variant="caption" display="block" color="text.secondary" key={line}>{line}</Typography>)}
        </Box>
      </Stack>
    </Collapse>}
  </>;
}

export function FollowUpPills({ items, disabled, onSend }: {
  items: FollowUp[]; disabled: boolean; onSend: (item: FollowUp) => void;
}) {
  if (!items.length) return null;
  return <Stack direction="row" flexWrap="wrap" useFlexGap gap={0.75} mt={1} aria-label="Follow-up questions">
    {items.map(item => <Button key={item.key} disabled={disabled} variant="outlined" size="small"
      onClick={() => onSend(item)} endIcon={<NorthEastRounded />}
      sx={{ borderRadius: 5, borderColor: colors.lavenderBorder, bgcolor: 'rgba(255,255,255,.8)',
        fontSize: 12, py: 0.6, px: 1.35, textAlign: 'left', overflowWrap: 'anywhere',
        '& .MuiButton-endIcon > svg': { fontSize: 14, color: colors.dustyMauve },
        '&:hover': { bgcolor: colors.softLavender, borderColor: colors.dustyMauve } }}>
      {item.label}
    </Button>)}
  </Stack>;
}
