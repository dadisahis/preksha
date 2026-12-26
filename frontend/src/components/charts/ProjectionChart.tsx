import { Box, Stack, Typography } from '@mui/material';
import { prekshaColors } from '@/theme';
import { formatCompactINR } from '@/utils/format';

interface DualLineChartProps {
  title: string;
  legendPrimary: string;
  legendSecondary: string;
  primaryColor?: string;
  secondaryColor?: string;
  labels: string[];
  primarySeries: number[];
  secondarySeries: number[];
  splitIndex?: number;
  splitLabel?: string;
  height?: number;
  subtitle?: string;
}

export function DualLineChart({
  title,
  legendPrimary,
  legendSecondary,
  primaryColor = prekshaColors.inkBlack,
  secondaryColor = prekshaColors.sagePositive,
  labels,
  primarySeries,
  secondarySeries,
  splitIndex,
  splitLabel,
  height = 220,
  subtitle,
}: DualLineChartProps) {
  const width = 640;
  const padLeft = 56;
  const padRight = 24;
  const padTop = 28;
  const padBottom = 34;

  const allVals = [...primarySeries, ...secondarySeries];
  const minVal = Math.min(...allVals);
  const maxVal = Math.max(...allVals);
  const range = Math.max(maxVal - minVal, 1000);
  const yMin = minVal - range * 0.18;
  const yMax = maxVal + range * 0.18;

  const innerW = width - padLeft - padRight;
  const innerH = height - padTop - padBottom;

  const xFor = (i: number) =>
    labels.length === 1 ? padLeft + innerW / 2 : padLeft + (i / (labels.length - 1)) * innerW;
  const yFor = (v: number) => padTop + innerH - ((v - yMin) / (yMax - yMin)) * innerH;

  const toPath = (series: number[]) =>
    series.map((v, i) => `${i === 0 ? 'M' : 'L'} ${xFor(i).toFixed(1)} ${yFor(v).toFixed(1)}`).join(' ');

  const ticks = [yMin + (yMax - yMin) * 0.15, yMin + (yMax - yMin) * 0.5, yMin + (yMax - yMin) * 0.85];

  return (
    <Box
      sx={{
        bgcolor: prekshaColors.warmIvory,
        borderRadius: 4,
        p: 2.25,
        border: `1px solid ${prekshaColors.sandBorder}`,
      }}
    >
      <Stack
        direction={{ xs: 'column', sm: 'row' }}
        justifyContent="space-between"
        alignItems={{ xs: 'flex-start', sm: 'center' }}
        spacing={1}
        mb={1.5}
      >
        <Box>
          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
            {title}
          </Typography>
          {subtitle && (
            <Typography variant="caption" sx={{ display: 'block' }}>
              {subtitle}
            </Typography>
          )}
        </Box>
        <Stack direction="row" spacing={2} alignItems="center">
          <Stack direction="row" spacing={0.75} alignItems="center">
            <Box sx={{ width: 14, height: 2.5, bgcolor: primaryColor, borderRadius: 2 }} />
            <Typography variant="caption" sx={{ color: prekshaColors.inkBlack, fontWeight: 600 }}>
              {legendPrimary}
            </Typography>
          </Stack>
          <Stack direction="row" spacing={0.75} alignItems="center">
            <Box
              sx={{
                width: 14,
                height: 2.5,
                bgcolor: secondaryColor,
                borderRadius: 2,
              }}
            />
            <Typography variant="caption" sx={{ color: secondaryColor, fontWeight: 600 }}>
              {legendSecondary}
            </Typography>
          </Stack>
        </Stack>
      </Stack>

      <Box
        component="svg"
        viewBox={`0 0 ${width} ${height}`}
        sx={{ width: '100%', height: 'auto', display: 'block' }}
      >
        {/* Horizontal Gridlines */}
        {ticks.map((tick, idx) => (
          <g key={idx}>
            <line
              x1={padLeft}
              y1={yFor(tick)}
              x2={width - padRight}
              y2={yFor(tick)}
              stroke={prekshaColors.sandBorder}
              strokeWidth="1"
            />
            <text
              x={padLeft - 10}
              y={yFor(tick) + 4}
              textAnchor="end"
              fill={prekshaColors.mutedGrey}
              fontSize="11"
              fontFamily="Fira Code, monospace"
            >
              {formatCompactINR(tick)}
            </text>
          </g>
        ))}

        {/* Optional Split Vertical Divider */}
        {splitIndex !== undefined && (
          <g>
            <line
              x1={xFor(splitIndex)}
              y1={padTop - 8}
              x2={xFor(splitIndex)}
              y2={height - padBottom}
              stroke={prekshaColors.mutedGrey}
              strokeDasharray="4 4"
              strokeWidth="1.25"
            />
            {splitLabel && (
              <text
                x={xFor(splitIndex)}
                y={padTop - 12}
                textAnchor="middle"
                fill={prekshaColors.warmGrey}
                fontSize="10.5"
                fontFamily="Commissioner, sans-serif"
                fontWeight="600"
              >
                {splitLabel}
              </text>
            )}
          </g>
        )}

        {/* Primary line */}
        <path
          d={toPath(primarySeries)}
          fill="none"
          stroke={primaryColor}
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {/* Secondary line */}
        <path
          d={toPath(secondarySeries)}
          fill="none"
          stroke={secondaryColor}
          strokeWidth="2.5"
          strokeDasharray="6 5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {/* End dots */}
        <circle
          cx={xFor(primarySeries.length - 1)}
          cy={yFor(primarySeries[primarySeries.length - 1])}
          r="4.5"
          fill={primaryColor}
        />
        <circle
          cx={xFor(secondarySeries.length - 1)}
          cy={yFor(secondarySeries[secondarySeries.length - 1])}
          r="4.5"
          fill={secondaryColor}
        />

        {splitIndex !== undefined && (
          <circle
            cx={xFor(splitIndex)}
            cy={yFor(primarySeries[splitIndex])}
            r="4.5"
            fill={prekshaColors.inkBlack}
          />
        )}

        {/* X Labels */}
        {labels.map((label, i) => (
          <text
            key={label}
            x={xFor(i)}
            y={height - 10}
            textAnchor="middle"
            fill={prekshaColors.warmGrey}
            fontSize="11"
            fontFamily="Fira Code, monospace"
          >
            {label}
          </text>
        ))}
      </Box>
    </Box>
  );
}

interface IrregularCashFlowChartProps {
  delayed: boolean;
}

export function IrregularCashFlowChart({ delayed }: IrregularCashFlowChartProps) {
  const width = 640;
  const height = 250;
  const padLeft = 56;
  const padRight = 24;
  const padTop = 26;
  const padBottom = 38;

  const yMin = -6000;
  const yMax = 18000;
  const innerW = width - padLeft - padRight;
  const innerH = height - padTop - padBottom;

  const xForDay = (day: number) => padLeft + ((day - 1) / 29) * innerW;
  const yFor = (val: number) => padTop + innerH - ((val - yMin) / (yMax - yMin)) * innerH;
  const yZero = yFor(0);

  const inflowDay = delayed ? 27 : 20;

  // Step path points: (day, balance)
  const points: [number, number][] = [
    [1, 12000],
    [5, 12000],
    [5, 6000],
    [10, 6000],
    [10, 2000],
    [15, 2000],
    [15, -3000],
    [inflowDay, -3000],
    [inflowDay, 15000],
    [30, 15000],
  ];

  const pathD = points
    .map(([d, v], i) => `${i === 0 ? 'M' : 'L'} ${xForDay(d).toFixed(1)} ${yFor(v).toFixed(1)}`)
    .join(' ');

  const xMarkers = [
    { day: 1, label: '1st (₹12k)' },
    { day: 5, label: '5th (₹6k)' },
    { day: 10, label: '10th (₹2k)' },
    { day: 15, label: '15th (−₹3k)', warn: true },
    { day: 20, label: delayed ? '20th' : '20th (+₹15k)', active: !delayed },
    { day: 27, label: delayed ? '27th (+₹15k)' : '27th', active: delayed },
  ];

  return (
    <Box
      sx={{
        bgcolor: prekshaColors.warmIvory,
        borderRadius: 4,
        p: 2.25,
        border: `1px solid ${prekshaColors.sandBorder}`,
      }}
    >
      <Box
        component="svg"
        viewBox={`0 0 ${width} ${height}`}
        sx={{ width: '100%', height: 'auto', display: 'block' }}
      >
        {/* Terracotta funding gap shaded region */}
        <rect
          x={xForDay(15)}
          y={yZero}
          width={xForDay(inflowDay) - xForDay(15)}
          height={yFor(-3000) - yZero}
          fill={prekshaColors.terracottaTint}
        />

        {/* Y Gridlines */}
        {[15000, 0, -3000].map((val) => (
          <g key={val}>
            <line
              x1={padLeft}
              y1={yFor(val)}
              x2={width - padRight}
              y2={yFor(val)}
              stroke={val === 0 ? prekshaColors.warmGrey : prekshaColors.sandBorder}
              strokeDasharray={val === 0 ? '4 4' : undefined}
              strokeWidth="1"
            />
            <text
              x={padLeft - 10}
              y={yFor(val) + 4}
              textAnchor="end"
              fill={val < 0 ? prekshaColors.terracottaWarn : prekshaColors.mutedGrey}
              fontSize="11"
              fontFamily="Fira Code, monospace"
            >
              {val > 0 ? `+₹${val / 1000}k` : val < 0 ? `−₹${Math.abs(val) / 1000}k` : '₹0'}
            </text>
          </g>
        ))}

        {/* Step line */}
        <path d={pathD} fill="none" stroke={prekshaColors.inkBlack} strokeWidth="2.75" strokeLinejoin="round" />

        {/* Gap highlight segment */}
        <line
          x1={xForDay(15)}
          y1={yFor(-3000)}
          x2={xForDay(inflowDay)}
          y2={yFor(-3000)}
          stroke={prekshaColors.terracottaWarn}
          strokeWidth="3.25"
        />

        {/* Key dots */}
        <circle cx={xForDay(15)} cy={yFor(-3000)} r="5" fill={prekshaColors.terracottaWarn} />
        <circle cx={xForDay(inflowDay)} cy={yFor(15000)} r="5" fill={prekshaColors.sagePositive} />

        {/* X Axis labels */}
        {xMarkers.map((m) => (
          <text
            key={m.day}
            x={xForDay(m.day)}
            y={height - 10}
            textAnchor="middle"
            fill={
              m.warn
                ? prekshaColors.terracottaWarn
                : m.active
                  ? prekshaColors.sagePositive
                  : prekshaColors.warmGrey
            }
            fontSize="10.5"
            fontWeight={m.warn || m.active ? '700' : '500'}
            fontFamily="Fira Code, monospace"
          >
            {m.label}
          </text>
        ))}
      </Box>
    </Box>
  );
}
