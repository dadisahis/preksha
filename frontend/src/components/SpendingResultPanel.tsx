import { LookBackResults } from '@/components/LookBackResults';
import { useFinancialData } from '@/context/FinancialData';
import { ExecutionAssets } from '@/components/ExecutionAssets';
import { BarChart } from '@mui/x-charts/BarChart';
import { LineChart } from '@mui/x-charts/LineChart';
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
  const { data } = useFinancialData();
  if (response?.look_back) return <LookBackResults result={response.look_back} accounts={data?.accounts ?? []} layout="chat" presentation={response.simulation?.presentation} />;
  if (pending) return <Card><CardContent sx={{ p: 3.5 }}>
    <Typography variant="h3" mb={2}>Spending details</Typography>
    <Typography>Checking recorded spending for the requested period...</Typography>
  </CardContent></Card>;
  if (response?.execution) return <ExecutionAssets responseId={response.id} execution={response.execution}
    components={response.components ?? []} language={response.language} tags={response.scope?.tags} />;
  if (response?.status === 'no_data') return <Card sx={{ height: '100%' }}><CardContent sx={{ p: 3.5 }}>
    <Typography variant="h3" mb={1.5}>No recorded data found</Typography>
    <Typography color="text.secondary">
      Preksha found no matching ledger entries for this question and period. Try another date or broaden the scope.
    </Typography>
  </CardContent></Card>;
  if (response?.report) {
    const report = response.report;
    const dimension = report.spec.dimension.replaceAll('_', ' ');
    const measure = report.spec.measure.replaceAll('_', ' ');
    const format = (value: number) => report.unit === 'count' ? String(value) : money(value);
    const labels = report.rows.map(row => row.label.replaceAll('_', ' '));
    const series = [{ label: measure, data: report.rows.map(row => report.unit === 'count' ? row.value : row.value / 100) }];
    return <Card><CardContent><Typography variant="h3">{measure} by {dimension}</Typography>
      {report.first_record && <Typography>Matching records from {report.first_record} to {report.last_record}</Typography>}
      {!labels.length ? <Typography>No matching recorded expenses.</Typography>
        : response.presentation?.type === 'bar' ? <BarChart height={280} xAxis={[{scaleType:'band', data:labels}]} series={series}/>
        : response.presentation?.type === 'line' ? <LineChart height={280} xAxis={[{scaleType:'point', data:labels}]} series={series}/>
        : <TableContainer><Table size="small"><TableHead><TableRow><TableCell>{dimension}</TableCell>
            <TableCell align="right">{measure}</TableCell></TableRow></TableHead><TableBody>
          {report.rows.map(row => <TableRow key={row.label}><TableCell>{row.label.replaceAll('_', ' ')}</TableCell>
            <TableCell align="right">{format(row.value)}</TableCell></TableRow>)}
        </TableBody></Table></TableContainer>}
      <Typography>Total {format(report.total)}</Typography>
    </CardContent></Card>;
  }
  if (response?.monthly) {
    const rows = response.monthly.rows;
    const view = response.presentation;
    const labels = rows.map(row => new Intl.DateTimeFormat(response.language, {
      month: 'short', year: 'numeric', timeZone: 'UTC',
    }).format(new Date(row.month)));
    const series = [{ data: rows.map(row => row.net_paise / 100), label: 'Net spending (INR)' }];
    return <Card><CardContent><Typography variant="h3">Monthly spending</Typography>
      {!rows.length ? <Typography>No matching recorded expenses.</Typography>
        : view?.type === 'bar' ? <BarChart height={280} xAxis={[{ scaleType: 'band', data: labels }]} series={series} />
        : view?.type === 'line' ? <LineChart height={280} xAxis={[{ scaleType: 'point', data: labels }]} series={series} />
        : <TableContainer><Table size="small"><TableHead><TableRow>
          <TableCell>Month</TableCell><TableCell align="right">Net spending</TableCell>
        </TableRow></TableHead><TableBody>{rows.map((row, index) => <TableRow key={row.month}>
          <TableCell>{labels[index]}</TableCell><TableCell align="right">{money(row.net_paise)}</TableCell>
        </TableRow>)}</TableBody></Table></TableContainer>}
    </CardContent></Card>;
  }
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
