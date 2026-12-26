import {
  Alert, Box, Card, CardContent, Chip, Stack, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, Typography,
} from '@mui/material';
import type { ConversationResponse } from '@/api/conversation';
import { prekshaColors } from '@/theme';

const money = (paise: number) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', minimumFractionDigits: 2,
}).format(paise / 100);

export function SpendingResultPanel({ response, pending = false }: {
  response?: ConversationResponse;
  pending?: boolean;
}) {
  if (pending) return <Card><CardContent sx={{ p: 3.5 }}>
    <Typography variant="h3" mb={2}>Spending details</Typography>
    <Typography>Checking recorded spending for the requested period...</Typography>
  </CardContent></Card>;
  const result = response?.spending;
  if (!result) return <Card sx={{ height: '100%' }}><CardContent sx={{ p: 3.5 }}>
    <Typography variant="h3" mb={2}>Spending details</Typography>
    <Typography color="text.secondary">{response?.status === 'clarification'
      ? 'Your answer will appear here once the requested scope and period are clear.'
      : 'Ask about total spending, groceries, food delivery or another category.'}</Typography>
  </CardContent></Card>;
  return <Card><CardContent sx={{ p: { xs: 2.5, md: 3.5 } }}>
    <Stack spacing={3}>
      <Box>
        <Typography variant="caption">Recorded spending</Typography>
        <Typography variant="h2">{(result.category?.replaceAll('_', ' ') ?? 'Total spending')}</Typography>
        <Typography variant="body2" color="text.secondary">{result.start_date} – {result.end_date}</Typography>
      </Box>
      <Box sx={{ bgcolor: prekshaColors.inkBlack, color: 'white', p: 3, borderRadius: 4 }}>
        <Typography variant="body2" color="inherit">Net spending</Typography>
        <Typography variant="h2" color="inherit" mt={1}>{money(result.net_spent_paise)}</Typography>
      </Box>
      <Stack direction="row" justifyContent="space-between" spacing={2}>
        <Box><Typography variant="caption">Purchases</Typography><Typography variant="h4">{money(result.gross_spent_paise)}</Typography></Box>
        <Box><Typography variant="caption">Refunds received</Typography><Typography variant="h4">{money(result.refunds_paise)}</Typography></Box>
        <Box><Typography variant="caption">Records</Typography><Typography variant="h4">{result.transaction_count}</Typography></Box>
      </Stack>
      {response.narration_status === 'fallback' && <Alert severity="info">
        The recorded spending result is available. Its explanation could not be generated.
      </Alert>}
      <Typography variant="caption">
        Net spending includes refunds received during this period. Transfers are excluded.
      </Typography>
      <Box>
        <Typography variant="h4" mb={1.5}>Supporting transactions</Typography>
        {result.evidence.length === 0 ? <Typography>No matching recorded transactions.</Typography> :
          <TableContainer><Table size="small">
            <TableHead><TableRow><TableCell>Date</TableCell><TableCell>Category</TableCell><TableCell align="right">Amount</TableCell></TableRow></TableHead>
            <TableBody>{result.evidence.map((entry) => <TableRow key={entry.id} title={entry.id}>
              <TableCell>{entry.occurred_on}</TableCell>
              <TableCell>{(entry.category?.replaceAll('_', ' ') ?? 'Uncategorized')}</TableCell>
              <TableCell align="right">{money(entry.amount_paise)}</TableCell>
            </TableRow>)}</TableBody>
          </Table></TableContainer>}
        {result.evidence_truncated && <Typography variant="caption">
          Showing {result.evidence.length} of {result.transaction_count} records. Totals include all matches.
        </Typography>}
      </Box>
    </Stack>
  </CardContent></Card>;
}
