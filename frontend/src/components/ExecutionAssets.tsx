import { Box, Card, CardContent, Chip, Stack, Table, TableBody, TableCell, TableHead, TableRow, Typography } from '@mui/material';
import { BarChart } from '@mui/x-charts/BarChart';
import { LineChart } from '@mui/x-charts/LineChart';
import { ChartsReferenceLine } from '@mui/x-charts/ChartsReferenceLine';
import type { ExecutionResult, FinancialComponent, FinancialDataset, FinancialMetric } from '@/api/conversation';
import { prekshaColors as colors } from '@/theme';

interface Props {
  execution: ExecutionResult;
  components: FinancialComponent[];
  language: string;
}

export function ExecutionAssets({ execution, components, language }: Props) {
  const money = (value: number) => new Intl.NumberFormat(language, { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(value / 100);
  const number = (value: number) => new Intl.NumberFormat(language, {maximumFractionDigits: 2}).format(value);
  const date = (value: string) => new Intl.DateTimeFormat(language, {day:'numeric',month:'short',year:'numeric', timeZone:'UTC'}).format(new Date(value));
  const formatMetric = (metric: FinancialMetric) => {
    if (metric.value === null) return metric.unavailable_reason ?? 'Unavailable';
    if (metric.unit === 'date') return date(String(metric.value));
    if (metric.unit === 'percent') return new Intl.NumberFormat(language, {style:'percent',maximumFractionDigits:2}).format(Number(metric.value)/100);
    return metric.unit === 'INR_paise' ? money(Number(metric.value)) : number(Number(metric.value));
  };
  const formatValue = (dataset: FinancialDataset, value: number) => dataset.unit === 'count' ? number(value) : money(value);
  const kpi = (component: FinancialComponent) => {
    const metric = execution.metrics[component.metric_ref ?? ''];
    if (!metric || metric.value === null) return null;
    const tone = metric.tone;
    return <Card sx={{ bgcolor: tone === 'positive' ? colors.sageTint : tone === 'warning' ? colors.terracottaTint : colors.softLavender,
      border: '1px solid', borderColor: tone === 'warning' ? colors.terracottaWarn : colors.lavenderBorder, borderRadius: 3 }}>
      <CardContent><Typography variant="body2">{component.label ?? metric.label}</Typography>
        <Typography sx={{ mt:1, fontSize:'1.65rem', fontWeight:600, overflowWrap:'anywhere',
          color: tone === 'positive' ? colors.sagePositive : tone === 'warning' ? colors.terracottaDark : colors.inkBlack }}>{formatMetric(metric)}</Typography>
        <Typography variant="caption">{metric.basis}</Typography>
      </CardContent>
    </Card>;
  };
  const timeline = (component: FinancialComponent, dataset: FinancialDataset) => <Stack spacing={2}>
    {dataset.events.map((event, index) => <Box key={index} sx={{ pl:2, borderLeft:'2px solid', borderColor:colors.dustyMauve }}>
      <Typography variant="caption">{date(event.date)}</Typography>
      <Typography>{event.description}</Typography>
      <Stack direction="row" justifyContent="space-between" alignItems="center">
        <Typography color={event.direction === 'income' ? colors.sagePositive : colors.inkBlack}>
          {event.direction === 'income' ? '+' : '-'}{money(event.amount_paise)}
        </Typography><Chip size="small" label={event.status} />
      </Stack>
    </Box>)}
  </Stack>;
  const cashflow = (component: FinancialComponent, dataset: FinancialDataset) => {
    const comparison = component.type === 'scenario_comparison';
    const chartMoney = (value: number | null) => value === null ? '' : money(value*100);
    const points = dataset.points;
    const series = [{ id:'baseline', label:'Baseline', data:points.map(p=>p.balance_paise/100),
      color:colors.dustyMauve, valueFormatter:chartMoney }, ...(comparison ? [{id:'scenario',label:'Scenario', data:points.map(p=>p.alternative_paise === null ? null : p.alternative_paise/100),
      color:colors.sagePositive,valueFormatter:chartMoney}] : [])];
    const gaps = points.filter(p => p.balance_paise < 0 || (p.alternative_paise !== null && p.alternative_paise < 0));
    const recovery = points.filter((p,i) => i>0 && points[i-1].balance_paise<0 && p.balance_paise>=0);
    return <Box>
      <LineChart height={260} yAxis={[{width:58,valueFormatter:(value: number)=>new Intl.NumberFormat(language,{notation:'compact',maximumFractionDigits:1}).format(value)}]} xAxis={[{scaleType:'point', data:points.map(p=>date(p.date))}]}
        series={[...series, {id:'baseline-deficit', label:'Baseline deficit', area:true,
          data:points.map(p=>p.balance_paise<0?p.balance_paise/100:null), color:colors.terracottaWarn,valueFormatter:chartMoney},
          ...(comparison ? [{id:'scenario-deficit',label:'Scenario deficit',area:true,
            data:points.map(p=>p.alternative_paise !== null && p.alternative_paise<0?p.alternative_paise/100:null),
            color:colors.terracottaDark,valueFormatter:chartMoney}] : [])]} grid={{ horizontal: true }}>
        <ChartsReferenceLine y={0} label="0" lineStyle={{stroke:colors.terracottaWarn,strokeDasharray:'4 4'}} />
      </LineChart>
      {gaps.length>0 && <Box sx={{ bgcolor:colors.terracottaTint, borderRadius:2, p:1.5 }}>
        <Typography variant="body2" color={colors.terracottaDark}>{
          gaps.map(p=>date(p.date)).join(', ')}</Typography>
        <Typography variant="caption">Negative balance dates</Typography>
      </Box>}
      {recovery.length>0 && <Typography variant="caption">Recovery {recovery.map(p=>date(p.date)).join(', ')}</Typography>}
    </Box>;
  };
  const grouped = (component: FinancialComponent, dataset: FinancialDataset) => {
    if (component.type === 'table') return <Table size="small"><TableHead><TableRow>
      <TableCell>{component.label ?? dataset.label}</TableCell><TableCell align="right">{dataset.unit === 'count' ? 'Count' : 'INR'}</TableCell>
    </TableRow></TableHead><TableBody>{dataset.rows.map(row=><TableRow key={row.label}>
      <TableCell>{row.label.replaceAll('_',' ')}</TableCell><TableCell align="right">{formatValue(dataset,row.value)}</TableCell>
    </TableRow>)}</TableBody></Table>;
    const divisor = dataset.unit === 'count' ? 1 : 100;
    const labels = dataset.rows.map(({ label }) =>
      label.charAt(0).toLocaleUpperCase(language) + label.slice(1).replaceAll('_', ' '));
    const series = [{
      data: dataset.rows.map(row => row.value / divisor),
      color: colors.dustyMauve,
      label: component.label ?? dataset.label,
      valueFormatter: (value: number | null) => value === null ? '' : formatValue(dataset, value * divisor),
    }];
    if (component.type === 'bar') {
      // Keep the exact amounts readable in the narrow Assets panel and on touch screens.
      const rowHeight = 60;
      return <Box sx={{ display: 'grid', gridTemplateColumns: 'minmax(112px, 26%) minmax(0, 1fr)', mt: 1 }}>
        <Box>{dataset.rows.map((row, index) => <Stack key={row.label} justifyContent="center"
          sx={{ height: rowHeight, pr: 1 }}>
          <Typography variant="caption" lineHeight={1.25}>{labels[index]}</Typography>
          <Typography variant="body2" fontWeight={600}>{formatValue(dataset, row.value)}</Typography>
        </Stack>)}</Box>
        <BarChart layout="horizontal" hideLegend height={labels.length * rowHeight} margin={0}
          yAxis={[{ scaleType: 'band', data: labels, position: 'none', categoryGapRatio: 0.45 }]}
          xAxis={[{ position: 'none' }]} series={series} borderRadius={5} />
      </Box>;
    }
    return <LineChart hideLegend height={260} xAxis={[{ scaleType: 'point', data: labels }]} series={series} />;
  };
  const registry = { cash_flow:cashflow, scenario_comparison:cashflow, commitments_timeline:timeline, table:grouped, bar:grouped, line:grouped };
  return <Stack spacing={2}>
    {components.map((component,index) => {
      if (component.type === 'kpi_card') return <Box key={index}>{kpi(component)}</Box>;
      const dataset = execution.datasets[component.dataset_ref ?? ''];
      if (!dataset) return null;
      return <Card key={index} sx={{bgcolor:colors.pureWhite,border:'1px solid',borderColor:colors.lavenderBorder}}>
        <CardContent><Typography variant="h4" mb={1}>{component.label??dataset.label}</Typography>
          <Typography variant="caption">{component.type === 'scenario_comparison'
            ? execution.context.basis + ' baseline / hypothetical scenario' : execution.context.basis}</Typography>
          {registry[component.type](component,dataset)}
        </CardContent>
      </Card>;
    })}
    {execution.context.assumptions.length>0 && <Box component="details">
      <Typography component="summary" variant="caption">Assumptions</Typography>
      {execution.context.assumptions.map((text,index)=><Typography key={index} variant="caption" display="block">{text}</Typography>)}
    </Box>}
  </Stack>;
}
