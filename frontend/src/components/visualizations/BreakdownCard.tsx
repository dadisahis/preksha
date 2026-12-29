import { Box, Button, IconButton, Stack, Tooltip, Typography } from '@mui/material';
import BarChartRounded from '@mui/icons-material/BarChartRounded';
import PieChartRounded from '@mui/icons-material/PieChartRounded';
import DonutLargeRounded from '@mui/icons-material/DonutLargeRounded';
import TableChartOutlined from '@mui/icons-material/TableChartOutlined';
import ShowChartRounded from '@mui/icons-material/ShowChartRounded';
import { useState } from 'react';
import { BarChart } from '@mui/x-charts/BarChart';
import { LineChart } from '@mui/x-charts/LineChart';
import type { ExecutionResult, FinancialComponent, FinancialDataset } from '@/api/conversation';
import type { BreakdownView } from '@/api/visualization.generated';
import { useAppDispatch, useAppSelector } from '@/store';
import { setChartView } from '@/store/conversationSlice';
import { prekshaColors as colors } from '@/theme';
import { ShareChart } from './ShareChart';
import { TransactionTagPill } from '../TransactionControls';

const choices = [
  ['bar', 'Bar chart', BarChartRounded],
  ['pie', 'Pie chart', PieChartRounded],
  ['donut', 'Donut chart', DonutLargeRounded],
  ['line', 'Line chart', ShowChartRounded],
  ['table', 'Table', TableChartOutlined],
] as const;

interface Props {
  id: string;
  component: FinancialComponent;
  dataset: FinancialDataset;
  context: ExecutionResult['context'];
  language: string;
  tags?: string[];
  format: (value: number) => string;
}

export function BreakdownCard({ id, component, dataset, context, language, tags, format }: Props) {
  const dispatch = useAppDispatch();
  const selected = useAppSelector(state => state.conversation.views?.[id]);
  const view = selected ?? (component.type as BreakdownView);
  const [expanded, setExpanded] = useState(false);
  const { rows } = dataset;
  const shares = rows.some(r => r.value > 0) && rows.every(r => r.value >= 0);
  const monthly = dataset.granularity === 'month' || (dataset.granularity === undefined && rows.every(r => /^\d{4}-\d{2}(-01)?$/.test(r.label)));
  const month = new Intl.DateTimeFormat(language, { month: 'short', year: 'numeric', timeZone: 'UTC' });
  const labels = rows.map(({ label }) => monthly ? month.format(new Date(label)) :
    label.charAt(0).toLocaleUpperCase(language) + label.slice(1).replaceAll('_', ' '));
  const date = new Intl.DateTimeFormat(language, { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
  const period = context.start_date && context.end_date
    ? date.formatRange(new Date(context.start_date), new Date(context.end_date)) : null;
  const divisor = dataset.unit === 'count' ? 1 : 100;
  const limit = 6;
  const collapsible = (view === 'bar' || view === 'table') && rows.length > limit;
  const visible = collapsible && !expanded ? rows.slice(0, limit) : rows;
  const series = [{
    data: visible.map(row => row.value / divisor), color: colors.dustyMauve,
    valueFormatter: (value: number | null) => value === null ? '' : format(Math.round(value * divisor)),
  }];
  const title = component.label || dataset.label;
  return <Box sx={{ containerType: 'inline-size', fontVariantNumeric: 'tabular-nums' }}>
    <Stack direction="row" alignItems="center" flexWrap="wrap" gap={1} mb={1.5}>
      <Box sx={{ flex: '1 1 180px' }}>
        <Typography sx={{ fontWeight: 600, fontSize: '1rem', lineHeight: 1.4 }}>{title}</Typography>
        {!!tags?.length && <Stack direction="row" useFlexGap flexWrap="wrap" gap={.4} mt={.5} aria-label="Tags counted">
          {tags.map(tag => <TransactionTagPill key={tag} name={tag} />)}
        </Stack>}
        {period && <Typography variant="caption" color="text.secondary">{period}</Typography>}
      </Box>
      <Stack direction="row" role="group" aria-label="Chart type" sx={{
        bgcolor: colors.canvasTint, borderRadius: 5, p: '3px', gap: '2px',
      }}>
        {choices.map(([key, name, Icon]) => {
          if ((key === 'pie' || key === 'donut') && !shares) return null;
          if (key === 'line' && (!(monthly || dataset.granularity) || rows.length < 2) && view !== key) return null;
          return <Tooltip key={key} title={name}>
            <IconButton aria-label={name} aria-pressed={view === key} size="small"
              onClick={() => dispatch(setChartView({ id, view: key }))}
              sx={{ width: 32, height: 32, color: 'text.secondary',
                '&[aria-pressed=true]': { bgcolor: colors.inkBlack, color: 'white' } }}>
              <Icon sx={{ fontSize: 18 }} />
            </IconButton>
          </Tooltip>;
        })}
      </Stack>
    </Stack>
    {view === 'table' && <Box component="table" aria-label={title} sx={{ width: '100%', borderCollapse: 'collapse',
      fontSize: '.875rem', '& td, & th': { py: .85, borderBottom: '1px solid', borderColor: 'divider' },
      '& th': { textAlign: 'left', fontWeight: 400 }, '& td': { textAlign: 'right', fontWeight: 600 } }}>
      <tbody>{visible.map((row,i) => <tr key={row.label}><th scope="row">{labels[i]}</th><td>{format(row.value)}</td></tr>)}</tbody>
    </Box>}
    {view === 'bar' && <Box sx={{ display: 'grid', alignItems: 'center', gap: 1,
        gridTemplateColumns: 'minmax(80px, 23%) minmax(0, 1fr) auto' }}>
        <Box>{visible.map((row,i) => <Typography key={row.label} title={labels[i]} sx={{
          height: 40, display: 'flex', alignItems: 'center', lineHeight: 1.2, fontSize: '.82rem',
          overflowWrap: 'anywhere' }}>{labels[i]}</Typography>)}</Box>
        <BarChart layout="horizontal" hideLegend height={visible.length * 40} margin={0}
          yAxis={[{ scaleType: 'band', data: labels.slice(0, visible.length), position: 'none', categoryGapRatio: 0.56 }]}
          xAxis={[{ position: 'none' }]} series={series} borderRadius={5} />
        <Box>{visible.map(row => <Typography key={row.label} sx={{ lineHeight: '40px', fontSize: '.84rem',
          fontWeight: 600, textAlign: 'right' }}>{format(row.value)}</Typography>)}</Box>
      </Box>}
    {view === 'line' && <LineChart hideLegend height={240}
      xAxis={[{ scaleType: 'point', data: labels }]} series={series} />}
    {(view === 'pie' || view === 'donut') && <ShareChart component={{ ...component, type: view }}
      dataset={dataset} language={language} format={format} labels={labels} />}
    {collapsible && <Button size="small" sx={{ mt: 1 }} onClick={() => setExpanded(!expanded)}>
      {expanded ? 'Show less' : 'Show all (' + rows.length + ')'}
    </Button>}
  </Box>;
}
