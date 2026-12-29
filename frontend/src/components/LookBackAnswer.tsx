import { Box, Button, Chip, Stack, Typography } from '@mui/material';
import type { ReactNode } from 'react';
import AutoAwesomeRounded from '@mui/icons-material/AutoAwesomeRounded';
import ArrowOutwardRounded from '@mui/icons-material/ArrowOutwardRounded';
import type { ConversationResponse } from '@/api/conversation';
import type { AccountData } from '@/api/financial';
import { LookBackResults, AssumptionChips, categoryLabels } from '@/components/LookBackResults';
import { AnswerHighlights } from '@/components/AnswerHighlights';
import { prekshaColors as c } from '@/theme';

export function LookBackAnswer({ response, accounts, onOpen, onQuestion, speechAction, disabled = false }: {
  response: ConversationResponse; accounts: AccountData[]; onOpen: () => void;
  onQuestion: (question: string) => void; speechAction?: ReactNode; disabled?: boolean;
}) {
  const result = response.look_back!;
  const gaps = result.replay?.scenario.gaps;
  return <Stack spacing={1.3}>
    <Stack direction="row" justifyContent="space-between" gap={1} alignItems="center">
      <Box><Typography sx={{ fontSize: 13, fontWeight: 650 }}>Look Back · {categoryLabels[result.request.category]} (−{result.request.percentage}%)</Typography>
        <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>Historical what-if simulation · {result.request.start_date} – {result.request.end_date}</Typography></Box>
      <Button size="small" onClick={onOpen} endIcon={<ArrowOutwardRounded sx={{ fontSize: 12 }} />} sx={{ fontSize: 10, border: '1px solid', borderColor: c.lavenderBorder, borderRadius: 9, whiteSpace: 'nowrap' }}>Open Simulation</Button>
    </Stack>
    <Box sx={{ p: 1.5, bgcolor: 'rgba(255,255,255,.9)', borderRadius: 3 }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1}>
        <Typography sx={{ fontSize: 10 }}><AutoAwesomeRounded sx={{ fontSize: 12, color: c.dustyMauve, verticalAlign: 'middle', mr: .6 }} />Assumptions detected from your question</Typography>
        <Button size="small" onClick={onOpen} sx={{ fontSize: 9, bgcolor: '#F1EFE7', borderRadius: 9, px: 1, py: .2 }}>Edit assumptions</Button>
      </Stack>
      <AssumptionChips result={result} accounts={accounts} />
    </Box>
    <Box sx={{ p: { xs: 1.5, sm: 2 }, borderRadius: 3, bgcolor: 'rgba(255,255,255,.94)', border: '1px solid', borderColor: c.lavenderBorder }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" flexWrap="wrap" gap={1} mb={1}>
        <Typography sx={{ fontSize: 11 }}><AutoAwesomeRounded sx={{ fontSize: 13, color: c.dustyMauve, verticalAlign: 'middle', mr: .6 }} />Preksha · Look Back comparison</Typography>
        <Stack direction="row" gap={.5} alignItems="center">{speechAction}
          <Chip size="small" label={gaps ? gaps.length ? gaps.length + ' funding gaps' : 'No funding gaps' : 'Expense comparison'} sx={{ bgcolor: gaps && !gaps.length ? c.sageTint : '#F1EFE7', fontSize: 9, height: 21 }} />
        </Stack>
      </Stack>
      <Typography sx={{ fontSize: 12, lineHeight: 1.75, mb: 1.5, whiteSpace: 'pre-wrap' }}>{response.answer}</Typography>
      <LookBackResults result={result} accounts={accounts} layout="chat" presentation={response.simulation?.presentation} />
      <AnswerHighlights response={response} />
    </Box>
    <Stack direction="row" useFlexGap flexWrap="wrap" gap={.6}>
      {['Try a 40% reduction.', 'Use the last three months.', 'Compare dining out instead.', 'Show the monthly breakdown.', 'Explain the cash impact.'].map(text => <Button key={text} size="small" disabled={disabled} onClick={() => onQuestion(text)} sx={{ bgcolor: 'rgba(255,255,255,.85)', fontSize: 9.5, px: 1.3, py: .3, borderRadius: 9, border: '1px solid #E4DED8' }}>{text}</Button>)}
    </Stack>
  </Stack>;
}
