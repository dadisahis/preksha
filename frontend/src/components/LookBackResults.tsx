import { ExecutionAssets } from '@/components/ExecutionAssets';
import type { SimulationArtifact } from '@/api/lookBack';
import { useState } from 'react';
import { Accordion, AccordionSummary, AccordionDetails, Box, Chip, Stack, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import ExpandMoreRounded from '@mui/icons-material/ExpandMoreRounded';
import CheckCircleOutlineRounded from '@mui/icons-material/CheckCircleOutlineRounded';
import { LineChart } from '@mui/x-charts/LineChart';
import { BarChart } from '@mui/x-charts/BarChart';
import type { LookBackResult } from '@/api/lookBack';
import type { AccountData } from '@/api/financial';
import { prekshaColors as c } from '@/theme';
import { transactionCategoryOptionsForKind } from '@/components/TransactionControls';

export const money = (value: number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(value / 100);
export const categoryLabels: Record<string, string> = Object.fromEntries(transactionCategoryOptionsForKind('expense'));
export const shortDate = (value: string) => new Date(value + 'T12:00:00Z').toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
export function monthlyResult(result: LookBackResult) {
  const rows = new Map<string, { reduction: number; actual: number | null; hypothetical: number | null }>();
  // Include even months with no eligible purchases.
  const cursor = new Date(result.request.start_date.slice(0, 7) + '-01T12:00:00Z');
  const last = result.request.end_date.slice(0, 7);
  while (cursor.toISOString().slice(0, 7) <= last) {
    rows.set(cursor.toISOString().slice(0, 7), { reduction: 0, actual: null, hypothetical: null });
    cursor.setUTCMonth(cursor.getUTCMonth() + 1);
  }
  result.accounts.forEach(a => a.changes.forEach(change => {
    rows.get(change.occurred_on.slice(0, 7))!.reduction += change.original_paise - change.hypothetical_paise;
  }));
  result.replay?.baseline.days.forEach((d, i) => {
    const row = rows.get(d.date.slice(0, 7))!;
    row.actual = d.closing_balance_paise;
    row.hypothetical = result.replay!.scenario.days[i].closing_balance_paise;
  });
  return [...rows].map(([month, row]) => ({ month, ...row }));
}
const panel = { border: '1px solid', borderColor: c.sandBorder, borderRadius: '18px', bgcolor: 'rgba(255,255,255,.88)', p: { xs: 1.75, md: 2 } };
const accordion = { bgcolor: 'rgba(246,245,239,.8)', border: '1px solid', borderColor: c.sandBorder, borderRadius: '12px !important', boxShadow: 'none', '&:before': { display: 'none' }, '& .MuiAccordionSummary-root': { minHeight: 43 }, '& .MuiAccordionSummary-content': { my: 1 } };

export function AssumptionChips({ result, accounts = [] }: { result: LookBackResult; accounts?: AccountData[] }) {
  const name = (id: string) => accounts.find(a => a.id === id)?.name ?? 'Selected account';
  return <Stack direction="row" useFlexGap flexWrap="wrap" gap={.8} sx={{ '& .MuiChip-root': { bgcolor: '#F1EFE7', fontSize: 11, height: 'auto', py: .4, '& .MuiChip-label': { whiteSpace: 'normal' } } }}>
    <Chip label={'Category: ' + categoryLabels[result.request.category]} />
    {result.request.merchant && <Chip label={'Merchant: ' + result.request.merchant} />}
    <Chip label={'Reduction: ' + result.request.percentage + '%'} />
    <Chip label={shortDate(result.request.start_date) + ' – ' + shortDate(result.request.end_date)} />
    <Chip label={'Spending accounts: ' + result.request.account_ids.map(name).join(' + ')} />
    <Chip label={'Daily balance: ' + (result.request.replay_account_id ? name(result.request.replay_account_id) : 'Not requested')} />
  </Stack>;
}
export function LookBackResults({ result, accounts = [], layout = 'workspace', presentation }: {
  result: LookBackResult; accounts?: AccountData[]; layout?: 'workspace' | 'chat'; presentation?: SimulationArtifact['presentation'];
}) {
  const additional = presentation?.components.filter(item =>
    !['actual','hypothetical','reduction','cash_improvement'].includes(item.metric_ref ?? '') && item.dataset_ref !== 'comparison' && (layout === 'chat' || !['monthly_reduction','spending_comparison'].includes(item.dataset_ref ?? ''))) ?? [];
  const selectedMonthly = presentation?.components.find(item => item.dataset_ref === 'monthly_reduction');
  const selectedSpending = presentation?.components.find(item => item.dataset_ref === 'spending_comparison');
  const [showAll, setShowAll] = useState(false);
  const replay = result.replay;
  const rows = monthlyResult(result);
  const accountName = (id: string) => accounts.find(a => a.id === id)?.name ?? 'Selected account';
  const replayName = result.request.replay_account_id ? accountName(result.request.replay_account_id) : '';
  const changes = result.accounts.flatMap(a => a.changes.map(change => ({ ...change, account_id: a.account_id })));
  const minBalance = replay ? Math.min(...replay.baseline.days.map(d => d.closing_balance_paise)) : null;
  const gapDays = replay?.scenario.days.filter(d => d.closing_balance_paise < 0).length;
  const peak = replay ? Math.max(...replay.scenario.days.map(d => d.funding_required_paise)) : null;
  const last = replay?.baseline.days.at(-1);
  const final = replay?.scenario.days.at(-1);
  const isChat = layout === 'chat';
  const stat = (title: string, value: number, note: string, bg?: string) => <Box key={title} sx={{ ...panel, p: 1.5, bgcolor: bg ?? '#FBFAF6', minWidth: 0 }}>
    <Typography sx={{ fontSize: 11, lineHeight: 1.35 }}>{title}</Typography>
    <Typography sx={{ fontSize: { xs: 19, md: 23 }, fontWeight: 650, letterSpacing: '-.5px', mt: .7, fontVariantNumeric: 'tabular-nums' }}>{money(value)}</Typography>
    <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: .5 }}>{note}</Typography>
  </Box>;
  const chart = <Box sx={panel}>
    <Stack direction="row" justifyContent="space-between" gap={1}><Typography variant="subtitle2">Daily cash balance · {replayName}</Typography>
      <Typography sx={{ fontSize: 10, whiteSpace: 'nowrap' }}><span style={{ color: c.dustyMauve }}>— Recorded</span> &nbsp; <span style={{ color: c.sagePositive }}>— Hypothetical</span></Typography></Stack>
    <Typography sx={{ fontSize: 11, color: 'text.secondary', mt: .5 }}>
      {replay ? 'Closing cash improves by ' + money(replay.ending_balance_difference_paise) + ' · zero balance marks the funding threshold.' : 'Daily replay is unavailable for this scope.'}
    </Typography>
    {replay && <LineChart height={isChat ? 215 : 195}
      margin={{ left: 63, right: 10, top: 18, bottom: 27 }}
      xAxis={[{ scaleType: 'point', data: replay.baseline.days.map(d => d.date), tickLabelStyle: { fontSize: 9 },
        tickInterval: (_value, index) => index === 0 || !!replay?.baseline.days[index]?.date.endsWith('-01'),
        valueFormatter: v => new Date(String(v) + 'T12:00:00Z').toLocaleDateString('en-IN', { month: 'short', day: 'numeric' }) }]}
      yAxis={[{ width: 60, tickLabelStyle: { fontSize: 9 }, valueFormatter: (v: number) => new Intl.NumberFormat('en-IN', { notation: 'compact', style: 'currency', currency: 'INR', maximumFractionDigits: 1 }).format(v) }]}
      series={[
        { id: 'recorded', label: 'Recorded', data: replay.baseline.days.map(d => d.closing_balance_paise / 100), color: c.dustyMauve, showMark: false, valueFormatter: v => money((v ?? 0) * 100) },
        { id: 'hypothetical', label: 'Hypothetical', data: replay.scenario.days.map(d => d.closing_balance_paise / 100), color: c.sagePositive, showMark: false, valueFormatter: v => money((v ?? 0) * 100) },
        ...(replay.scenario.gaps.length ? [{
          id: 'deficit', label: 'Funding shortfall', data: replay.scenario.days.map(d => Math.min(0, d.closing_balance_paise / 100)),
          area: true, color: c.terracottaTint, showMark: false, valueFormatter: (v: number | null) => money((v ?? 0) * 100),
        }] : []),
        { id: 'zero', label: 'Zero balance', data: replay.baseline.days.map(() => 0), color: c.terracottaWarn, showMark: false, valueFormatter: () => money(0) },
      ]} hideLegend sx={{ '& .MuiLineElement-series-recorded': { strokeDasharray: '4 3', strokeWidth: 1.5 }, '& .MuiLineElement-series-zero': { strokeDasharray: '3 4', strokeWidth: 1 } }} />}
    {replay && <Typography sx={{ fontSize: 11, color: replay.scenario.gaps.length ? c.terracottaDark : c.sagePositive }}>
      {replay.scenario.gaps.length ? replay.scenario.gaps.length + ' funding gap(s) in the hypothetical timeline.' :
        'No funding gaps in the hypothetical timeline.'}
      {minBalance !== null && ' Lowest recorded closing balance: ' + money(minBalance) + '.'}
    </Typography>}
  </Box>;
  const monthly = <Box sx={panel}>
    <Typography variant="subtitle2">Monthly comparison</Typography>
    <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: .5 }}>Expense reduction across selected accounts. {replay && 'Closing balances cover ' + replayName + '.'}</Typography>
    <Box sx={{ overflowX: 'auto' }}><Table size="small" sx={{ '& .MuiTableCell-root': { fontSize: 10.5, py: 1, px: .8, whiteSpace: 'nowrap' } }}>
      <TableHead><TableRow><TableCell>Month</TableCell><TableCell align="right">Expense reduction</TableCell>{replay && <><TableCell align="right">Recorded closing</TableCell><TableCell align="right">Hypothetical closing</TableCell></>}</TableRow></TableHead>
      <TableBody>{rows.map(row => <TableRow key={row.month}><TableCell>{row.month}</TableCell><TableCell align="right" sx={{ color: c.sagePositive }}>{money(row.reduction)}</TableCell>
        {replay && <><TableCell align="right">{money(row.actual!)}</TableCell><TableCell align="right" sx={{ fontWeight: 600, color: c.sagePositive }}>{money(row.hypothetical!)}</TableCell></>}
      </TableRow>)}</TableBody>
    </Table></Box>
  </Box>;
  const gaps = <Box sx={panel}>
    <Stack direction="row" justifyContent="space-between" gap={1}><Typography variant="subtitle2">Funding-gap analysis</Typography>
      <Chip size="small" label={replay ? gapDays ? gapDays + ' deficit days' : 'No funding gaps' : 'Unavailable'} sx={{ fontSize: 10, height: 22, bgcolor: replay && !gapDays ? c.sageTint : '#F1EFE7' }} /></Stack>
    {replay ? <>
      <Box sx={{ bgcolor: '#F5F4ED', borderRadius: 2, p: 1.5, mt: 1.5, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2 }}>
        <Box><Typography sx={{ fontSize: 10 }}>Dates & duration</Typography><Typography sx={{ fontSize: 12, color: c.sagePositive }}>{gapDays} days</Typography></Box>
        <Box><Typography sx={{ fontSize: 10 }}>Peak shortfall</Typography><Typography sx={{ fontSize: 12 }}>{money(peak!)}</Typography></Box>
      </Box>
      {replay.scenario.gaps.map(g => <Typography key={g.start_date} sx={{ fontSize: 11, mt: 1 }}>{shortDate(g.start_date)} – {shortDate(g.last_shortfall_date)} · {g.duration_days} days · {money(g.peak_shortfall_paise)} peak · {g.recovery_date ? 'Recovered ' + shortDate(g.recovery_date) : 'Unrecovered at period end'}</Typography>)}
      <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: 1 }}>Recorded gaps: {replay.baseline.gaps.length}. Hypothetical gaps: {replay.scenario.gaps.length}. Verified for the replay account and included dates.</Typography>
    </> : <Typography sx={{ fontSize: 12, color: 'text.secondary', mt: 1 }}>Choose a replay account with sufficient balance evidence to calculate funding gaps.</Typography>}
  </Box>;
  return <Stack spacing={1.5}>
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: isChat ? 'repeat(3, 1fr)' : replay ? 'repeat(4, 1fr)' : 'repeat(3, 1fr)' }, gap: 1 }}>
      {stat('Recorded spending', result.actual_net_paise, 'After recorded refunds')}
      {stat('Hypothetical spending', result.hypothetical_net_paise, 'After the expense reduction')}
      {stat('Expense reduction', result.reduction_paise, 'Total spend lowered', c.softLavender)}
      {!isChat && replay && stat('Additional closing cash', replay.ending_balance_difference_paise, replayName, c.sageTint)}
    </Box>
    {presentation && additional.length > 0 && <Box>
      <Typography sx={{ fontSize: 10, color: 'text.secondary', mb: 1 }}>{presentation.source === 'model' ? 'Relevant insights selected by Preksha' : 'Supporting scenario insights'}</Typography>
      <Stack spacing={1.25}>
        <ExecutionAssets showAssumptions={false} responseId="scenario-insight-kpis" execution={presentation.execution} components={additional.filter(item => item.type === 'kpi_card')} language="en-IN" />
        <ExecutionAssets showAssumptions={false} responseId="scenario-insight-views" execution={presentation.execution} components={additional.filter(item => item.type !== 'kpi_card')} language="en-IN" />
      </Stack>
    </Box>}
    {replay && isChat && <Box sx={{ bgcolor: '#EAF2E9', border: '1px solid #D7E4D4', borderRadius: 3, p: 1.5, display: 'flex', justifyContent: 'space-between', gap: 1 }}>
      <Box><Typography sx={{ fontSize: 12 }}>Additional cash in {replayName}</Typography><Typography sx={{ fontSize: 10, color: 'text.secondary' }}>Recorded closing {money(last!.closing_balance_paise)} → hypothetical closing {money(final!.closing_balance_paise)}</Typography></Box>
      <Typography sx={{ color: c.sagePositive, fontWeight: 650, whiteSpace: 'nowrap' }}>+{money(replay.ending_balance_difference_paise)}</Typography>
    </Box>}
    {!isChat && <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>Expense reduction covers all selected accounts. Credit-card settlements remain unchanged; only the selected replay account contributes to additional closing cash.</Typography>}
    {isChat ? <>{chart}{monthly}{gaps}</> : <>
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', lg: '1fr 1fr' }, gap: 1.5 }}>
        {presentation && selectedSpending ? <Box sx={{ minWidth: 0 }}><ExecutionAssets showAssumptions={false} responseId="spending-view"
          execution={presentation.execution} components={[selectedSpending]} language="en-IN" /></Box> : <>        <Box sx={panel}><Typography variant="subtitle2">Recorded vs. hypothetical spending</Typography>
          <Stack spacing={2.5} mt={3}>{[['Recorded', result.actual_net_paise, c.dustyMauve], ['Hypothetical', result.hypothetical_net_paise, c.sagePositive]].map(([label, amount, color]) =>
            <Box key={label}><Stack direction="row" justifyContent="space-between"><Typography sx={{ fontSize: 11 }}>{label}</Typography><Typography sx={{ fontSize: 11, fontWeight: 600 }}>{money(Number(amount))}</Typography></Stack>
              <Box sx={{ height: 11, bgcolor: '#F1EAF1', borderRadius: 9, mt: .8, overflow: 'hidden' }}><Box sx={{ width: result.actual_net_paise > 0 ? Math.max(0, Math.min(100, Number(amount) / result.actual_net_paise * 100)) + '%' : '0%', height: '100%', bgcolor: color, borderRadius: 9 }} /></Box></Box>)}</Stack>
          <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: 3 }}>{result.accounts.length} spending accounts · refunds unchanged</Typography>
        </Box></>}

        {chart}
        {presentation && selectedMonthly ? <Box sx={{ minWidth: 0 }}><ExecutionAssets showAssumptions={false} responseId="monthly-view"
          execution={presentation.execution} components={[selectedMonthly]} language="en-IN" /></Box> : <>        <Box sx={panel}><Typography variant="subtitle2">Monthly expense reduction</Typography>
          <BarChart height={190} xAxis={[{ scaleType: 'band', data: rows.map(r => r.month), tickLabelStyle: { fontSize: 9 } }]} yAxis={[{ width: 48, tickLabelStyle: { fontSize: 9 } }]}
            series={[{ data: rows.map(r => r.reduction / 100), color: c.dustyMauve, valueFormatter: v => money((v ?? 0) * 100) }]} hideLegend borderRadius={7} />
          <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>Sum of monthly reductions: {money(result.reduction_paise)}</Typography>
        </Box></>}

        {gaps}
      </Box>
      {monthly}
    </>}
    <Box>
      <Accordion disableGutters sx={accordion}><AccordionSummary expandIcon={<ExpandMoreRounded fontSize="small" />}><Typography sx={{ fontSize: 12 }}>Account breakdown ({result.accounts.length} accounts)</Typography></AccordionSummary><AccordionDetails>
        <Box sx={{ overflowX: 'auto' }}><Table size="small"><TableHead><TableRow>{['Account', 'Recorded net', 'Hypothetical', 'Reduction'].map(h => <TableCell key={h} sx={{ fontSize: 11 }}>{h}</TableCell>)}</TableRow></TableHead><TableBody>
          {result.accounts.map(a => <TableRow key={a.account_id}><TableCell sx={{ fontSize: 11 }}>{accountName(a.account_id)}</TableCell>{[a.actual_net_paise, a.hypothetical_net_paise, a.reduction_paise].map((v, i) => <TableCell key={i} sx={{ fontSize: 11 }}>{money(v)}</TableCell>)}</TableRow>)}
        </TableBody></Table></Box>
      </AccordionDetails></Accordion>
      <Accordion disableGutters sx={{ ...accordion, mt: .8 }}><AccordionSummary expandIcon={<ExpandMoreRounded fontSize="small" />}><Typography sx={{ fontSize: 12 }}>Changed purchases ({changes.length} transactions)</Typography></AccordionSummary><AccordionDetails>
        <Box sx={{ overflowX: 'auto' }}><Table size="small"><TableHead><TableRow>{['Date', 'Account', 'Recorded', 'Hypothetical'].map(h => <TableCell key={h} sx={{ fontSize: 11 }}>{h}</TableCell>)}</TableRow></TableHead><TableBody>
          {(showAll ? changes : changes.slice(0, 12)).map(change => <TableRow key={change.entry_id}><TableCell sx={{ fontSize: 10 }}>{change.occurred_on}</TableCell><TableCell sx={{ fontSize: 10 }}>{accountName(change.account_id)}</TableCell><TableCell sx={{ fontSize: 10 }}>{money(change.original_paise)}</TableCell><TableCell sx={{ fontSize: 10 }}>{money(change.hypothetical_paise)}</TableCell></TableRow>)}
        </TableBody></Table></Box>
        {changes.length > 12 && <Typography component="button" onClick={() => setShowAll(v => !v)} sx={{ border: 0, bgcolor: 'transparent', color: c.sagePositive, cursor: 'pointer', fontSize: 11, p: 1 }}>{showAll ? 'Show fewer' : 'Show all ' + changes.length}</Typography>}
      </AccordionDetails></Accordion>
      <Accordion disableGutters sx={{ ...accordion, mt: .8 }}><AccordionSummary expandIcon={<ExpandMoreRounded fontSize="small" />}><Typography sx={{ fontSize: 12 }}>How Preksha calculated this</Typography></AccordionSummary><AccordionDetails>
        <Stack spacing={1}><Typography sx={{ fontSize: 11 }}>Net spending is purchases less refunds, calculated per account. The percentage reduction is distributed across eligible purchases using exact paise rounding. Original transactions and protected commitments stay unchanged.</Typography>
          {result.notes.map(note => <Typography key={note} sx={{ fontSize: 11, color: 'text.secondary' }}><CheckCircleOutlineRounded sx={{ fontSize: 12, verticalAlign: 'middle', mr: .6 }} />{note}</Typography>)}
          <Typography sx={{ fontSize: 11, color: 'text.secondary' }}>This is a retrospective comparison. It uses recorded data and does not guarantee a future outcome.</Typography>
        </Stack>
      </AccordionDetails></Accordion>
    </Box>
  </Stack>;
}
