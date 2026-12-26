import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  ButtonBase,
  Card,
  CardContent,
  Chip,
  Divider,
  IconButton,
  InputBase,
  Slider,
  Stack,
  Typography,
} from '@mui/material';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import TuneRoundedIcon from '@mui/icons-material/TuneRounded';
import MicNoneRoundedIcon from '@mui/icons-material/MicNoneRounded';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import HistoryRoundedIcon from '@mui/icons-material/HistoryRounded';
import {
  DualLineChart,
  IrregularCashFlowChart,
} from '@/components/charts/ProjectionChart';
import { ANANYA_LOOK_BACK_HISTORY, PERSONAS } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import {
  setClientPaymentDelayed,
  setExploreMode,
  setFoodReductionPercent,
  setLookAheadMonths,
  setLookBackRange,
  toggleExpenseReduction,
} from '@/store/simulationSlice';
import { prekshaColors } from '@/theme';
import { formatCompactINR, formatINR } from '@/utils/format';

export function ExplorePage() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const persona = PERSONAS[personaId];
  const {
    exploreMode,
    lookAheadMonths,
    expenseReduction,
    clientPaymentDelayed,
    lookBackRange,
    foodReductionPercent,
  } = useAppSelector((s) => s.simulation);

  const [refinementText, setRefinementText] = useState('');

  return (
    <Stack spacing={3}>
      {/* Mode Switcher Bar */}
      <Stack
        direction={{ xs: 'column', sm: 'row' }}
        justifyContent="space-between"
        alignItems={{ xs: 'flex-start', sm: 'center' }}
        spacing={2}
      >
        <Stack direction="row" spacing={1} flexWrap="wrap">
          <ButtonBase
            onClick={() => dispatch(setExploreMode('look-ahead'))}
            sx={{
              px: 2.5,
              py: 1,
              borderRadius: 9999,
              fontSize: '0.85rem',
              fontWeight: 600,
              bgcolor:
                exploreMode === 'look-ahead'
                  ? prekshaColors.dustyMauve
                  : prekshaColors.pureWhite,
              border: `1px solid ${
                exploreMode === 'look-ahead' ? 'transparent' : prekshaColors.sandBorder
              }`,
            }}
          >
            {personaId === 'ramesh'
              ? 'Look ahead — Irregular income'
              : 'Look ahead — Future simulations'}
          </ButtonBase>
          <ButtonBase
            onClick={() => dispatch(setExploreMode('look-back'))}
            sx={{
              px: 2.5,
              py: 1,
              borderRadius: 9999,
              fontSize: '0.85rem',
              fontWeight: 600,
              bgcolor:
                exploreMode === 'look-back'
                  ? prekshaColors.dustyMauve
                  : prekshaColors.pureWhite,
              border: `1px solid ${
                exploreMode === 'look-back' ? 'transparent' : prekshaColors.sandBorder
              }`,
            }}
          >
            Look back — Historical backtesting
          </ButtonBase>
        </Stack>

        {exploreMode === 'look-ahead' && personaId === 'ananya' && (
          <Stack
            direction="row"
            sx={{
              bgcolor: prekshaColors.pureWhite,
              border: `1px solid ${prekshaColors.sandBorder}`,
              borderRadius: 9999,
              p: 0.4,
            }}
          >
            {([3, 6, 12] as const).map((m) => (
              <ButtonBase
                key={m}
                onClick={() => dispatch(setLookAheadMonths(m))}
                sx={{
                  px: 1.75,
                  py: 0.55,
                  borderRadius: 9999,
                  fontSize: '0.78rem',
                  fontWeight: 600,
                  bgcolor:
                    lookAheadMonths === m ? prekshaColors.inkBlack : 'transparent',
                  color:
                    lookAheadMonths === m
                      ? prekshaColors.pureWhite
                      : prekshaColors.inkBlack,
                }}
              >
                {m} Months
              </ButtonBase>
            ))}
          </Stack>
        )}

        {exploreMode === 'look-back' && (
          <Stack
            direction="row"
            sx={{
              bgcolor: prekshaColors.pureWhite,
              border: `1px solid ${prekshaColors.sandBorder}`,
              borderRadius: 9999,
              p: 0.4,
            }}
          >
            {(['3M', '6M', '1Y'] as const).map((r) => (
              <ButtonBase
                key={r}
                onClick={() => dispatch(setLookBackRange(r))}
                sx={{
                  px: 1.75,
                  py: 0.55,
                  borderRadius: 9999,
                  fontSize: '0.78rem',
                  fontWeight: 600,
                  bgcolor: lookBackRange === r ? prekshaColors.inkBlack : 'transparent',
                  color:
                    lookBackRange === r
                      ? prekshaColors.pureWhite
                      : prekshaColors.inkBlack,
                }}
              >
                {r === '3M' ? '3 Months' : r === '6M' ? '6 Months' : '1 Year'}
              </ButtonBase>
            ))}
          </Stack>
        )}

        {exploreMode === 'look-ahead' && personaId === 'ramesh' && (
          <Typography variant="caption">Confirmed cash vs. anticipated &amp; hypothetical</Typography>
        )}
      </Stack>

      {/* SCREEN VARIANT 1: Ananya Look Ahead */}
      {exploreMode === 'look-ahead' && personaId === 'ananya' && (
        <LookAheadSalaried
          months={lookAheadMonths}
          expenseReduction={expenseReduction}
          refinementText={refinementText}
          setRefinementText={setRefinementText}
          onToggleReduction={() => dispatch(toggleExpenseReduction())}
          onSimulate={() => navigate('/ask')}
        />
      )}

      {/* SCREEN VARIANT 2: Ramesh Look Ahead (Irregular Income & Funding Gap) */}
      {exploreMode === 'look-ahead' && personaId === 'ramesh' && (
        <LookAheadIrregular
          delayed={clientPaymentDelayed}
          onChangeDelayed={(d) => dispatch(setClientPaymentDelayed(d))}
          onGoLookBack={() => dispatch(setExploreMode('look-back'))}
        />
      )}

      {/* SCREEN VARIANT 3: Look Back Historical Backtesting */}
      {exploreMode === 'look-back' && (
        <LookBackView
          personaName={persona.name}
          reductionPercent={foodReductionPercent}
          onChangeReduction={(v) => dispatch(setFoodReductionPercent(v))}
          onExploreFuture={() => dispatch(setExploreMode('look-ahead'))}
        />
      )}
    </Stack>
  );
}

function LookAheadSalaried({
  months,
  expenseReduction,
  refinementText,
  setRefinementText,
  onToggleReduction,
  onSimulate,
}: {
  months: number;
  expenseReduction: number;
  refinementText: string;
  setRefinementText: (v: string) => void;
  onToggleReduction: () => void;
  onSimulate: () => void;
}) {
  const start = 180000;
  const baseSpend = 40000;
  const adjustedSpend = baseSpend - expenseReduction;
  const noBreakClosing = start + 30000 * months;
  const breakClosing = start - baseSpend * months;
  const adjustedClosing = start - adjustedSpend * months;

  const labels = ['Oct (Hist.)', 'Nov (Hist.)', 'Dec (Now)', 'Jan (Est.)', 'Feb (Est.)', 'Mar (Est.)'];
  const baseSeries = [120000, 150000, 180000, 210000, 240000, 270000];
  const breakSeries = [120000, 150000, 180000, 180000 - adjustedSpend, 180000 - adjustedSpend * 2, 180000 - adjustedSpend * 3];

  return (
    <Box
      sx={{
        display: 'grid',
        gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.45fr) minmax(320px, 1fr)' },
        gap: 3,
      }}
    >
      {/* Left Main Card */}
      <Card>
        <CardContent sx={{ p: { xs: 2.75, md: 3.75 } }}>
          <Typography variant="caption" sx={{ display: 'block', mb: 0.75 }}>
            Scenario: “What if I take a {months}-month unpaid career break?”
          </Typography>

          <Stack direction="row" alignItems="baseline" spacing={1.5} flexWrap="wrap" mb={0.75}>
            <Typography
              className="tabular"
              sx={{
                fontFamily: '"Bricolage Grotesque", sans-serif',
                fontWeight: 600,
                fontSize: { xs: '2.2rem', md: '2.75rem' },
                lineHeight: 1.05,
              }}
            >
              {formatINR(adjustedClosing)}
            </Typography>
            <Typography variant="caption" sx={{ color: prekshaColors.sagePositive, fontWeight: 600 }}>
              Estimated closing balance
            </Typography>
          </Stack>

          <Typography variant="body2" color="text.secondary" mb={2}>
            Projected cash remaining after {months} months with ₹0 salary and{' '}
            {formatINR(adjustedSpend)}/mo expenses.
          </Typography>

          <Button
            variant="contained"
            startIcon={<TuneRoundedIcon fontSize="small" />}
            onClick={onToggleReduction}
            sx={{ mb: 3 }}
          >
            {expenseReduction > 0
              ? `−${formatINR(expenseReduction)}/mo applied (tap to clear)`
              : 'Apply −₹5,000/mo spend'}
          </Button>

          <DualLineChart
            title="Observed history (solid) vs. Conditional projection (dashed)"
            legendPrimary={`Baseline (${formatCompactINR(noBreakClosing)})`}
            legendSecondary={`${months}-Mo Break (${formatCompactINR(adjustedClosing)})`}
            secondaryColor={prekshaColors.dustyMauve}
            labels={labels}
            primarySeries={baseSeries}
            secondarySeries={breakSeries}
            splitIndex={2}
            splitLabel="Today (₹1,80,000)"
            height={230}
          />

          {/* Refine Conversationally Bar */}
          <Box
            sx={{
              mt: 3,
              bgcolor: prekshaColors.softLavender,
              borderRadius: 4,
              p: 2.25,
            }}
          >
            <Stack direction="row" justifyContent="space-between" mb={1}>
              <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                Refine conversationally
              </Typography>
              <Typography className="mono" variant="caption" sx={{ color: prekshaColors.sagePositive }}>
                With −{formatINR(expenseReduction)}/mo: {formatINR(adjustedClosing)}
              </Typography>
            </Stack>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1,
                bgcolor: prekshaColors.pureWhite,
                borderRadius: 9999,
                pl: 2,
                pr: 0.75,
                py: 0.6,
              }}
            >
              <InputBase
                fullWidth
                value={refinementText}
                onChange={(e) => setRefinementText(e.target.value)}
                placeholder="What if I also apply my −₹1,050/mo food delivery savings?"
                sx={{ fontSize: '0.88rem' }}
              />
              <IconButton size="small" sx={{ bgcolor: prekshaColors.softLavender }}>
                <MicNoneRoundedIcon fontSize="small" />
              </IconButton>
              <Button variant="contained" size="small" onClick={onSimulate}>
                Simulate
              </Button>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Right Column */}
      <Stack spacing={3}>
        <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2 }}>
          <Card>
            <CardContent sx={{ p: 2.5 }}>
              <Typography variant="caption" sx={{ display: 'block', mb: 0.75 }}>
                Baseline (No break)
              </Typography>
              <Typography
                className="tabular"
                sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.45rem' }}
              >
                {formatINR(noBreakClosing)}
              </Typography>
              <Typography variant="caption" sx={{ color: prekshaColors.sagePositive, fontWeight: 600 }}>
                +{formatINR(30000 * months)} saved
              </Typography>
            </CardContent>
          </Card>

          <Card sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite }}>
            <CardContent sx={{ p: 2.5 }}>
              <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mb: 0.75 }}>
                {months}-Month Break
              </Typography>
              <Typography
                className="tabular"
                sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.45rem' }}
              >
                {formatINR(breakClosing)}
              </Typography>
              <Typography variant="caption" sx={{ color: '#C4C2BA' }}>
                {formatINR(start - 35000 * months)} if −₹5k/mo
              </Typography>
            </CardContent>
          </Card>
        </Box>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="h4" mb={2}>
              Editable assumptions
            </Typography>
            <Stack spacing={1.25}>
              {[
                { label: 'Starting balance', value: formatINR(start) },
                { label: 'Break duration', value: `${months} months` },
                { label: 'Monthly salary (during break)', value: '₹0 (₹70,000 paused)' },
                {
                  label: 'Monthly expenses',
                  value: `${formatINR(baseSpend)} → ${formatINR(adjustedSpend)}`,
                  highlight: true,
                },
              ].map((row) => (
                <Stack
                  key={row.label}
                  direction="row"
                  justifyContent="space-between"
                  sx={{
                    px: 2,
                    py: 1.25,
                    borderRadius: 3,
                    bgcolor: row.highlight ? prekshaColors.softLavender : prekshaColors.warmIvory,
                  }}
                >
                  <Typography variant="caption" sx={{ color: prekshaColors.inkBlack }}>
                    {row.label}
                  </Typography>
                  <Typography className="mono" sx={{ fontSize: '0.8rem', fontWeight: 600 }}>
                    {row.value}
                  </Typography>
                </Stack>
              ))}
            </Stack>
            <Box sx={{ mt: 2.5 }}>
              <Typography variant="caption" sx={{ display: 'block', mb: 0.25 }}>
                How Preksha calculates this
              </Typography>
              <Typography className="mono" sx={{ fontSize: '0.82rem', fontWeight: 600 }}>
                {formatINR(start)} − ({months} × {formatINR(adjustedSpend)}) ={' '}
                {formatINR(adjustedClosing)}
              </Typography>
            </Box>
          </CardContent>
        </Card>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Typography variant="subtitle1" mb={1.75}>
              Monthly cash flow breakdown
            </Typography>
            <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 1.25 }}>
              {[1, 2, 3].map((m) => (
                <Box
                  key={m}
                  sx={{
                    bgcolor: m === 3 ? prekshaColors.softLavender : prekshaColors.warmIvory,
                    borderRadius: 3,
                    p: 1.5,
                    textAlign: 'center',
                  }}
                >
                  <Typography variant="caption" sx={{ display: 'block' }}>
                    Month {m}
                  </Typography>
                  <Typography className="mono" sx={{ fontSize: '0.82rem', fontWeight: 600 }}>
                    {formatINR(start - adjustedSpend * m)}
                  </Typography>
                </Box>
              ))}
            </Box>
          </CardContent>
        </Card>
      </Stack>
    </Box>
  );
}

function LookAheadIrregular({
  delayed,
  onChangeDelayed,
  onGoLookBack,
}: {
  delayed: boolean;
  onChangeDelayed: (d: boolean) => void;
  onGoLookBack: () => void;
}) {
  const gapDays = delayed ? 12 : 5;
  const endDate = delayed ? '27th' : '20th';

  return (
    <Stack spacing={3}>
      {/* Top Row: Question Card + Funding Gap Card */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.8fr) minmax(300px, 1fr)' },
          gap: 3,
        }}
      >
        <Card>
          <CardContent sx={{ p: { xs: 3, md: 4 } }}>
            <Stack direction="row" justifyContent="space-between" mb={1.25}>
              <Typography variant="caption" sx={{ fontWeight: 600 }}>
                Ramesh · Self-employed Electrician
              </Typography>
              <Typography className="mono" sx={{ fontSize: '0.8rem', fontWeight: 600 }}>
                Confirmed cash: ₹12,000
              </Typography>
            </Stack>
            <Typography variant="h2" sx={{ mb: 1.5 }}>
              “Agar client ne payment ek hafta late kiya, toh kya hoga?”
            </Typography>
            <Typography variant="body2" color="text.secondary" mb={3}>
              Starting with ₹12,000 confirmed cash, three upcoming obligations create a temporary
              funding gap on the <strong>15th</strong> before your anticipated ₹18,000 client
              payment arrives.
            </Typography>

            <Stack
              direction={{ xs: 'column', sm: 'row' }}
              justifyContent="space-between"
              alignItems={{ xs: 'flex-start', sm: 'center' }}
              spacing={1.5}
              sx={{
                bgcolor: prekshaColors.warmIvory,
                border: `1px solid ${prekshaColors.sandBorder}`,
                borderRadius: 4,
                p: 2,
              }}
            >
              <Box>
                <Typography variant="subtitle2">Anticipated client payment (₹18,000)</Typography>
                <Typography variant="caption">
                  {delayed
                    ? 'Delayed (27th) → 12-day funding gap (15th to 27th)'
                    : 'Baseline (20th) → 5-day funding gap (15th to 20th)'}
                </Typography>
              </Box>
              <Stack
                direction="row"
                sx={{
                  bgcolor: prekshaColors.pureWhite,
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  borderRadius: 9999,
                  p: 0.4,
                }}
              >
                <ButtonBase
                  onClick={() => onChangeDelayed(false)}
                  sx={{
                    px: 1.75,
                    py: 0.6,
                    borderRadius: 9999,
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    bgcolor: !delayed ? prekshaColors.inkBlack : 'transparent',
                    color: !delayed ? prekshaColors.pureWhite : prekshaColors.inkBlack,
                  }}
                >
                  20th (Baseline)
                </ButtonBase>
                <ButtonBase
                  onClick={() => onChangeDelayed(true)}
                  sx={{
                    px: 1.75,
                    py: 0.6,
                    borderRadius: 9999,
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    bgcolor: delayed ? prekshaColors.inkBlack : 'transparent',
                    color: delayed ? prekshaColors.pureWhite : prekshaColors.inkBlack,
                  }}
                >
                  27th (Delayed)
                </ButtonBase>
              </Stack>
            </Stack>
          </CardContent>
        </Card>

        <Card
          sx={{
            bgcolor: prekshaColors.terracottaTint,
            borderColor: '#EBC8BC',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <CardContent
            sx={{
              p: { xs: 3, md: 3.5 },
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <Box>
              <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.5}>
                <Typography
                  variant="caption"
                  sx={{ color: prekshaColors.terracottaDark, fontWeight: 600 }}
                >
                  Projected funding gap
                </Typography>
                <InfoOutlinedIcon sx={{ fontSize: 18, color: prekshaColors.terracottaDark }} />
              </Stack>
              <Typography
                className="tabular"
                sx={{
                  fontFamily: '"Bricolage Grotesque", sans-serif',
                  fontWeight: 600,
                  fontSize: '2.75rem',
                  color: prekshaColors.terracottaDark,
                  lineHeight: 1.05,
                }}
              >
                −₹3,000
              </Typography>
              <Typography variant="subtitle2" sx={{ color: prekshaColors.terracottaDark, mt: 0.75 }}>
                Begins on the 15th (School fees)
              </Typography>
            </Box>

            <Box sx={{ bgcolor: prekshaColors.pureWhite, borderRadius: 3.5, p: 2, mt: 2.5 }}>
              <Stack direction="row" justifyContent="space-between" mb={0.5}>
                <Typography variant="caption" sx={{ fontWeight: 600 }}>
                  Shortfall duration
                </Typography>
                <Typography
                  className="mono"
                  sx={{ fontSize: '0.78rem', fontWeight: 600, color: prekshaColors.terracottaDark }}
                >
                  {gapDays} days (15th–{endDate})
                </Typography>
              </Stack>
              <Typography variant="caption">
                Negative projected balances represent temporary funding gaps, not debt.
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Box>

      {/* Bottom Row: Step Chart + Obligations List */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.45fr) minmax(320px, 1fr)' },
          gap: 3,
        }}
      >
        <Stack spacing={3}>
          <Card>
            <CardContent sx={{ p: { xs: 2.5, md: 3.5 } }}>
              <Stack direction="row" justifyContent="space-between" alignItems="baseline" mb={2}>
                <Box>
                  <Typography variant="h4">Daily Cash Flow Timeline (1st – 30th)</Typography>
                  <Typography variant="caption">
                    Shaded terracotta zone highlights days below ₹0
                  </Typography>
                </Box>
                <Typography className="mono" sx={{ fontSize: '0.8rem', fontWeight: 600 }}>
                  Confirmed start: ₹12,000
                </Typography>
              </Stack>
              <IrregularCashFlowChart delayed={delayed} />
            </CardContent>
          </Card>

          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2 }}>
            <Card>
              <CardContent sx={{ p: 2.75 }}>
                <Typography variant="caption" sx={{ display: 'block', mb: 0.5 }}>
                  Baseline (Paid on 20th)
                </Typography>
                <Typography
                  sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.65rem' }}
                >
                  5-day gap
                </Typography>
                <Typography variant="caption">Ends month at +₹15,000</Typography>
              </CardContent>
            </Card>
            <Card sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite }}>
              <CardContent sx={{ p: 2.75 }}>
                <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mb: 0.5 }}>
                  Hypothetical (Delayed to 27th)
                </Typography>
                <Typography
                  sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.65rem' }}
                >
                  12-day gap
                </Typography>
                <Typography variant="caption" sx={{ color: '#C4C2BA' }}>
                  +7 extra days below ₹0
                </Typography>
              </CardContent>
            </Card>
          </Box>
        </Stack>

        <Stack spacing={3}>
          <Card>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="subtitle1" mb={2}>
                Upcoming obligations &amp; anticipated inflow
              </Typography>
              <Stack spacing={0}>
                {PERSONAS.ramesh.upcomingObligations.map((item, idx) => (
                  <Box key={item.id}>
                    <Stack
                      direction="row"
                      justifyContent="space-between"
                      alignItems="center"
                      sx={{
                        py: 1.5,
                        px: item.isFundingGapTrigger ? 1.5 : 0,
                        mx: item.isFundingGapTrigger ? -1.5 : 0,
                        borderRadius: 2.5,
                        bgcolor: item.isFundingGapTrigger
                          ? prekshaColors.terracottaTint
                          : 'transparent',
                      }}
                    >
                      <Box>
                        <Typography
                          variant="subtitle2"
                          sx={{
                            color: item.isFundingGapTrigger
                              ? prekshaColors.terracottaDark
                              : item.isAnticipated
                                ? prekshaColors.sagePositive
                                : prekshaColors.inkBlack,
                          }}
                        >
                          {item.title}
                        </Typography>
                        <Typography variant="caption">
                          {item.dayLabel}th · {item.subtitle}
                        </Typography>
                      </Box>
                      <Typography
                        className="mono"
                        sx={{
                          fontSize: '0.82rem',
                          fontWeight: 600,
                          color: item.isAnticipated
                            ? prekshaColors.sagePositive
                            : item.isFundingGapTrigger
                              ? prekshaColors.terracottaDark
                              : prekshaColors.inkBlack,
                        }}
                      >
                        {item.amount > 0 ? `+${formatINR(item.amount)}` : `−${formatINR(Math.abs(item.amount))}`}
                      </Typography>
                    </Stack>
                    {idx < PERSONAS.ramesh.upcomingObligations.length - 1 && <Divider />}
                  </Box>
                ))}
              </Stack>
            </CardContent>
          </Card>

          <Card sx={{ bgcolor: prekshaColors.softLavender, borderColor: 'transparent' }}>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="subtitle2" mb={0.75}>
                Could past choices have prevented this gap?
              </Typography>
              <Typography variant="body2" mb={2.25}>
                Replay the last 3 months to see how setting aside ₹1,000/mo from earlier jobs would
                have kept your 15th balance positive.
              </Typography>
              <Button
                variant="contained"
                endIcon={<HistoryRoundedIcon fontSize="small" />}
                onClick={onGoLookBack}
              >
                Explore in Look Back
              </Button>
            </CardContent>
          </Card>
        </Stack>
      </Box>
    </Stack>
  );
}

function LookBackView({
  personaName,
  reductionPercent,
  onChangeReduction,
  onExploreFuture,
}: {
  personaName: string;
  reductionPercent: number;
  onChangeReduction: (v: number) => void;
  onExploreFuture: () => void;
}) {
  const actualTotal = ANANYA_LOOK_BACK_HISTORY.reduce((sum, p) => sum + p.actualSpend, 0);
  const savingsTotal = Math.round(actualTotal * (reductionPercent / 100));
  const hypotheticalSpend = actualTotal - savingsTotal;
  const actualBalance = 180000;
  const hypotheticalBalance = actualBalance + savingsTotal;

  const labels = ANANYA_LOOK_BACK_HISTORY.map((p) => p.month);
  const actualSeries = ANANYA_LOOK_BACK_HISTORY.map((p) => p.actualBalance);
  let cumulativeSaving = 0;
  const hypoSeries = ANANYA_LOOK_BACK_HISTORY.map((p) => {
    cumulativeSaving += Math.round(p.actualSpend * (reductionPercent / 100));
    return p.actualBalance + cumulativeSaving;
  });

  const q3Actual = ANANYA_LOOK_BACK_HISTORY.slice(0, 3).reduce((s, p) => s + p.actualSpend, 0);
  const q4Actual = ANANYA_LOOK_BACK_HISTORY.slice(3).reduce((s, p) => s + p.actualSpend, 0);

  return (
    <Stack spacing={3}>
      {/* Hero Banner */}
      <Card>
        <CardContent sx={{ p: { xs: 3, md: 4 } }}>
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr', md: '1fr auto' },
              gap: 3,
              alignItems: 'center',
            }}
          >
            <Box>
              <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', mb: 0.75 }}>
                Historical backtesting · Observed records unchanged
              </Typography>
              <Typography variant="h1" sx={{ mb: 1.25 }}>
                What could have been?
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Testing: <strong>“What if I had spent {reductionPercent}% less on food delivery over the past six months?”</strong>
              </Typography>
            </Box>

            <Box
              sx={{
                bgcolor: prekshaColors.softLavender,
                borderRadius: 4,
                p: 3,
                minWidth: { xs: '100%', md: 240 },
              }}
            >
              <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                Potential additional savings
              </Typography>
              <Typography
                className="tabular"
                sx={{
                  fontFamily: '"Bricolage Grotesque", sans-serif',
                  fontWeight: 600,
                  fontSize: '2.25rem',
                  color: prekshaColors.sagePositive,
                  lineHeight: 1.15,
                  my: 0.5,
                }}
              >
                +{formatINR(savingsTotal)}
              </Typography>
              <Typography variant="caption" sx={{ display: 'block', mb: 2 }}>
                Over Jul–Dec ({formatINR(Math.round(savingsTotal / 6))}/mo)
              </Typography>
              <Button
                variant="contained"
                fullWidth
                endIcon={<ArrowForwardRoundedIcon />}
                onClick={onExploreFuture}
              >
                Explore future impact
              </Button>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Metrics + Slider Row */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.45fr) minmax(300px, 1fr)' },
          gap: 3,
        }}
      >
        <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(3, 1fr)' }, gap: 2 }}>
          <Card>
            <CardContent sx={{ p: 2.75 }}>
              <Typography variant="caption" sx={{ display: 'block', mb: 0.75 }}>
                Actual historical spend
              </Typography>
              <Typography
                className="tabular"
                sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.7rem' }}
              >
                {formatINR(actualTotal)}
              </Typography>
              <Typography variant="caption">₹3,500/mo avg · 42 orders</Typography>
            </CardContent>
          </Card>

          <Card>
            <CardContent sx={{ p: 2.75 }}>
              <Typography variant="caption" sx={{ display: 'block', mb: 0.75 }}>
                Hypothetical spend
              </Typography>
              <Typography
                className="tabular"
                sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.7rem' }}
              >
                {formatINR(hypotheticalSpend)}
              </Typography>
              <Typography variant="caption">With {reductionPercent}% reduction applied</Typography>
            </CardContent>
          </Card>

          <Card sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite }}>
            <CardContent sx={{ p: 2.75 }}>
              <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mb: 0.75 }}>
                Hypothetical balance
              </Typography>
              <Typography
                className="tabular"
                sx={{ fontFamily: '"Bricolage Grotesque", sans-serif', fontWeight: 600, fontSize: '1.7rem' }}
              >
                {formatINR(hypotheticalBalance)}
              </Typography>
              <Typography variant="caption" sx={{ color: '#C4C2BA' }}>
                vs. {formatINR(actualBalance)} actual
              </Typography>
            </CardContent>
          </Card>
        </Box>

        <Card>
          <CardContent sx={{ p: 3 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.5}>
              <Typography variant="subtitle1">Food delivery reduction</Typography>
              <Chip
                label={`${reductionPercent}%`}
                size="small"
                sx={{ bgcolor: prekshaColors.softLavender, fontWeight: 600 }}
              />
            </Stack>
            <Slider
              value={reductionPercent}
              min={10}
              max={50}
              step={5}
              onChange={(_, val) => onChangeReduction(val as number)}
              aria-label="Food delivery reduction percentage"
            />
            <Stack direction="row" justifyContent="space-between">
              <Typography variant="caption">10% (gentle)</Typography>
              <Typography variant="caption">30% (balanced)</Typography>
              <Typography variant="caption">50% (ambitious)</Typography>
            </Stack>
          </CardContent>
        </Card>
      </Box>

      {/* Chart + Breakdown */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.45fr) minmax(300px, 1fr)' },
          gap: 3,
        }}
      >
        <Card>
          <CardContent sx={{ p: { xs: 2.5, md: 3.5 } }}>
            <DualLineChart
              title="Actual vs. Hypothetical Cash Balance"
              subtitle="Solid line = observed balance · Mauve dashed = hypothetical replay"
              legendPrimary={`Actual (${formatCompactINR(actualBalance)})`}
              legendSecondary={`Hypothetical (${formatCompactINR(hypotheticalBalance)})`}
              secondaryColor={prekshaColors.dustyMauve}
              labels={labels}
              primarySeries={actualSeries}
              secondarySeries={hypoSeries}
              height={220}
            />
          </CardContent>
        </Card>

        <Stack spacing={3}>
          <Card>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="subtitle1" mb={1.5}>
                Monthly breakdown (Jul – Dec)
              </Typography>
              <Stack divider={<Divider />} spacing={1.25}>
                <Stack direction="row" justifyContent="space-between" pt={0.5}>
                  <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                    Jul – Sep (Q3)
                  </Typography>
                  <Typography className="mono" sx={{ fontSize: '0.78rem' }}>
                    Actual {formatINR(q3Actual)} → Est.{' '}
                    {formatINR(Math.round(q3Actual * (1 - reductionPercent / 100)))}
                  </Typography>
                </Stack>
                <Stack direction="row" justifyContent="space-between" pt={0.5}>
                  <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                    Oct – Dec (Q4)
                  </Typography>
                  <Typography className="mono" sx={{ fontSize: '0.78rem' }}>
                    Actual {formatINR(q4Actual)} → Est.{' '}
                    {formatINR(Math.round(q4Actual * (1 - reductionPercent / 100)))}
                  </Typography>
                </Stack>
              </Stack>
            </CardContent>
          </Card>

          <Card sx={{ bgcolor: prekshaColors.warmIvory }}>
            <CardContent sx={{ p: 2.75 }}>
              <Typography variant="subtitle2" mb={0.5}>
                Assumptions &amp; historical records
              </Typography>
              <Typography variant="caption">
                Derived from 42 simulated UPI food-delivery transactions for {personaName} between
                Jul 1 and Dec 24. Actual observed history stays unchanged.
              </Typography>
            </CardContent>
          </Card>
        </Stack>
      </Box>
    </Stack>
  );
}
