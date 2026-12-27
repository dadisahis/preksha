import { Box, Stack, Typography } from '@mui/material';
import { PieChart } from '@mui/x-charts/PieChart';
import type { FinancialComponent, FinancialDataset } from '@/api/conversation';
import { prekshaColors as colors } from '@/theme';

interface Props {
  component: FinancialComponent;
  dataset: FinancialDataset;
  labels: string[];
  language: string;
  format: (value: number) => string;
}

export function ShareChart({ component, dataset, labels, language, format }: Props) {
  const total = dataset.rows.reduce((sum, row) => sum + row.value, 0);
  if (total <= 0 || dataset.rows.some(row => row.value < 0)) return null;
  const donut = component.type === 'donut';
  const { show_percentage = true, show_legend = true } = component.params ?? {};
  const percent = new Intl.NumberFormat(language, { style: 'percent', maximumFractionDigits: 1 });
  const palette = [colors.dustyMauve, colors.sagePositive, colors.terracottaWarn, colors.warmGrey,
    colors.terracottaDark, colors.lavenderBorder, colors.mutedGrey, colors.inkBlack];
  const data = dataset.rows.map((row, id) => ({
    id, value: row.value, label: labels[id],
    color: palette[id] ?? 'hsl(' + ((id * 137.5) % 360) + ' 28% 53%)',
  }));
  const describe = (value: number) => format(value) +
    (show_percentage ? ' · ' + percent.format(value / total) : '');
  return <Box data-chart={component.type} sx={{ display: 'grid', gap: 2, alignItems: 'center',
    gridTemplateColumns: 'minmax(0,1fr)', '@container (min-width: 520px)': {
      gridTemplateColumns: show_legend ? 'minmax(200px, 42%) minmax(0, 1fr)' : '1fr',
    } }}>
    <Box sx={{ position: 'relative' }}>
      <PieChart hideLegend height={212} margin={4}
        sx={{ '& .MuiPieArc-root': { strokeWidth: 0.5 } }} series={[{
        data, innerRadius: donut ? '64%' : 0, outerRadius: '95%', paddingAngle: 0,
        valueFormatter: item => describe(item.value),
        arcLabel: !show_legend && show_percentage ? item => percent.format(item.value / total) : undefined,
        arcLabelMinAngle: 30,
      }]} />
      {donut && <Typography fontWeight={600} textAlign="center" variant="body2"
        sx={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', pointerEvents: 'none' }}>
        {format(total)}
      </Typography>}
    </Box>
    {show_legend && <Stack spacing={1}>{data.map(item => <Stack key={item.id} direction="row" spacing={1} alignItems="center">
      <Box sx={{ bgcolor: item.color, borderRadius: '50%', width: 10, height: 10, flexShrink: 0 }} />
      <Typography variant="body2" sx={{ flex: 1, overflowWrap: 'anywhere' }}>{item.label}</Typography>
      <Typography variant="body2" fontWeight={600}>{describe(item.value)}</Typography>
    </Stack>)}</Stack>}
  </Box>;
}
