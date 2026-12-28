import { Box, ButtonBase, Chip, Stack, Typography } from '@mui/material';
import { PieChart } from '@mui/x-charts/PieChart';
import type { ConversationResponse, FinancialComponent, FinancialDataset, FinancialMetric } from '@/api/conversation';
import type { ChatMessage } from '@/store/conversationSlice';
import { prekshaColors as c } from '@/theme';

const money = (value: number) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: value % 100 ? 2 : 0,
}).format(value / 100);
const date = (value: string) => new Intl.DateTimeFormat('en-IN', {
  day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
}).format(new Date(value));
function value(metric: FinancialMetric) {
  if (metric.value === null) return metric.unavailable_reason ?? 'Unavailable';
  if (metric.unit === 'INR_paise') return money(Number(metric.value));
  if (metric.unit === 'percent') return metric.value + '%';
  if (metric.unit === 'days') return metric.value + ' days';
  return String(metric.value);
}
function Preview({ component, dataset }: { component: FinancialComponent; dataset: FinancialDataset }) {
  const rows = dataset.rows ?? [];
  if (component.type === 'pie' || component.type === 'donut') {
    return <PieChart height={86} series={[{ data: rows.map((r, id) => ({ id, value: r.value, label: r.label })),
      innerRadius: component.type === 'donut' ? 22 : 0, outerRadius: 36 }]}
      colors={[c.dustyMauve, c.sagePositive, '#CCB5D0', '#7B8377', '#E1D7BF']}
      hideLegend />;
  }
  if (component.type === 'table') return <Stack spacing={.6} mt={1}>
    {rows.slice(0, 3).map((r, i) => <Stack key={i} direction="row" justifyContent="space-between" gap={1}>
      <Typography sx={{ fontSize: 10 }} noWrap>{r.label.replaceAll('_', ' ')}</Typography>
      <Typography sx={{ fontSize: 10 }}>{dataset.unit === 'INR_paise' ? money(r.value) : r.value}</Typography>
    </Stack>)}
    {rows.length > 3 && <Typography sx={{ fontSize: 9, color: 'text.secondary' }}>+{rows.length - 3} more rows</Typography>}
  </Stack>;
  if (dataset.points?.length || component.type === 'line') {
    const points = dataset.points ?? [];
    const series = points.length ? [points.map(p => p.balance_paise),
      ...(component.type === 'scenario_comparison' ? [points.map(p => p.alternative_paise ?? p.balance_paise)] : [])]
      : [rows.map(r => r.value)];
    const all = series.flat();
    if (!all.length) return null;
    const min = Math.min(...all), span = Math.max(...all) - min || 1;
    return <Box component="svg" aria-hidden="true" viewBox="0 0 240 60" sx={{ width: '100%', height: 60, mt: 1 }}>
      {series.map((data, index) => <polyline key={index} fill="none" stroke={index ? c.sagePositive : c.dustyMauve}
        strokeWidth="2" strokeDasharray={series.length > 1 && !index ? '3 3' : undefined}
        points={data.map((v, i) => (4 + i * 232 / Math.max(data.length - 1, 1)) + ',' + (54 - (v - min) * 48 / span)).join(' ')} />)}
    </Box>;
  }
  if (component.type === 'commitments_timeline') return <Typography sx={{ fontSize: 10, mt: 1 }}>
    {dataset.events.length} dated commitments
  </Typography>;
  const max = Math.max(...rows.map(r => Math.abs(r.value)), 1);
  return <Stack spacing={.55} mt={1}>
    {rows.slice(0, 4).map((r, i) => <Stack key={i} direction="row" alignItems="center" spacing={1}>
      <Typography noWrap sx={{ width: '35%', fontSize: 9 }}>{r.label.replaceAll('_', ' ')}</Typography>
      <Box sx={{ height: 5, width: Math.max(1, Math.abs(r.value) / max * 60) + '%', bgcolor: c.dustyMauve, borderRadius: 2 }} />
    </Stack>)}
  </Stack>;
}

export function ConversationAssetCards({ assets, onSelect }: { assets: ChatMessage[]; onSelect: (id: string) => void }) {
  const card = (id: string, response: ConversationResponse, component?: FinancialComponent, index = 0) => {
    const metric = component?.metric_ref ? response.execution?.metrics[component.metric_ref] : undefined;
    const dataset = component?.dataset_ref ? response.execution?.datasets[component.dataset_ref] : undefined;
    const title = component?.label ?? metric?.label ?? dataset?.label ?? 'Financial result';
    const kind = component?.type === 'kpi_card' ? 'Widget' : component?.type === 'scenario_comparison' ? 'Scenario'
      : component?.type === 'table' || response.presentation?.type === 'table' ? 'Table' : 'Chart';
    const context = response.execution?.context;
    return <ButtonBase key={index} onClick={() => onSelect(id)} aria-label={'View ' + title + ' in conversation'}
      sx={{ display: 'block', width: '100%', textAlign: 'left', border: '1px solid', borderColor: c.sandBorder,
        borderRadius: '18px', px: 1.6, py: 1.4, bgcolor: 'white', '&:hover': { borderColor: c.dustyMauve },
        '&:focus-visible': { outline: '2px solid', outlineColor: c.dustyMauve, outlineOffset: 2 } }}>
      <Stack direction="row" alignItems="center" justifyContent="space-between" gap={1} mb={.65}>
        <Chip size="small" label={kind} sx={{ height: 18, fontSize: 9, bgcolor: '#F2F0E9' }} />
        {metric && <Typography sx={{ fontSize: 11, fontWeight: 600,
          color: metric.tone === 'positive' ? c.sagePositive : metric.tone === 'warning' ? c.terracottaDark : c.inkBlack }}>{value(metric)}</Typography>}
      </Stack>
      <Typography sx={{ fontSize: 12, fontWeight: 600, lineHeight: 1.45 }}>{title}</Typography>
      {context?.start_date && <Typography sx={{ fontSize: 9, color: 'text.secondary', mt: .4 }}>
        {date(context.start_date)} - {context.end_date ? date(context.end_date) : ''}
      </Typography>}
      {component && dataset ? <Preview component={component} dataset={dataset} /> : !metric &&
        <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: .6 }}>{response.answer.slice(0, 120)}</Typography>}
    </ButtonBase>;
  };
  return <Stack spacing={1.2}>{assets.map(asset => <Stack id={'asset-' + asset.id} key={asset.id} spacing={1.2} sx={{ scrollMarginTop: 12 }}>
    {asset.response?.components?.length
      ? asset.response.components.map((component, i) => card(asset.id, asset.response!, component, i))
      : asset.response && card(asset.id, asset.response)}
  </Stack>)}</Stack>;
}
