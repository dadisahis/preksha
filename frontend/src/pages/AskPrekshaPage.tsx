import { useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  IconButton,
  InputBase,
  Stack,
  Typography,
} from '@mui/material';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import HistoryRoundedIcon from '@mui/icons-material/HistoryRounded';
import VolumeUpOutlinedIcon from '@mui/icons-material/VolumeUpOutlined';
import MicNoneRoundedIcon from '@mui/icons-material/MicNoneRounded';
import TuneRoundedIcon from '@mui/icons-material/TuneRounded';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import { DualLineChart } from '@/components/charts/ProjectionChart';
import { PERSONAS } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import {
  addMessage,
  resetConversation,
  setDraft,
} from '@/store/conversationSlice';
import { setExploreMode, toggleExpenseReduction } from '@/store/simulationSlice';
import { prekshaColors } from '@/theme';
import { formatINR } from '@/utils/format';

export function AskPrekshaPage() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const persona = PERSONAS[personaId];
  const messages = useAppSelector((s) => s.conversation.messagesByPersona[personaId]);
  const draft = useAppSelector((s) => s.conversation.draft);
  const expenseReduction = useAppSelector((s) => s.simulation.expenseReduction);
  const breakDurationMonths = useAppSelector((s) => s.simulation.breakDurationMonths);

  const baseMonthlySpend = persona.monthlyExpense;
  const adjustedMonthlySpend = Math.max(10000, baseMonthlySpend - expenseReduction);
  const baseClosing = persona.availableBalance - baseMonthlySpend * breakDurationMonths;
  const adjustedClosing = persona.availableBalance - adjustedMonthlySpend * breakDurationMonths;
  const improvement = adjustedClosing - baseClosing;

  const labels = ['Now', ...Array.from({ length: breakDurationMonths }, (_, i) => `Month ${i + 1}`)];
  const baseSeries = labels.map((_, i) => persona.availableBalance - baseMonthlySpend * i);
  const adjustedSeries = labels.map((_, i) => persona.availableBalance - adjustedMonthlySpend * i);

  const handleSend = () => {
    const text = draft.trim() || 'What if I extend the break to 4 months?';
    dispatch(
      addMessage({
        personaId,
        message: {
          id: `u-${Date.now()}`,
          sender: 'user',
          tag: `Follow-up · ${language}`,
          text: `“${text}”`,
        },
      }),
    );
    dispatch(
      addMessage({
        personaId,
        message: {
          id: `p-${Date.now() + 1}`,
          sender: 'preksha',
          tag: 'Preksha · Scenario preview',
          variant: 'scenario-update',
          deltaLabel: improvement > 0 ? `+${formatINR(improvement)}` : 'Baseline',
          text:
            personaId === 'ananya'
              ? `Using your current ${formatINR(persona.availableBalance)} balance and ${formatINR(adjustedMonthlySpend)}/mo spend, your closing balance after ${breakDurationMonths} months stays ${formatINR(adjustedClosing)}. Backend Sarvam intent parsing connects here next.`
              : `Aapke ${formatINR(persona.availableBalance)} confirmed cash ke saath, 15th school fees par −₹3,000 ka temporary gap dikh raha hai. Live backend simulation endpoint is the next step.`,
        },
      }),
    );
    dispatch(setDraft(''));
  };

  return (
    <Box
      sx={{
        display: 'grid',
        gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1fr) minmax(0, 1.05fr)' },
        gap: 3,
        alignItems: 'stretch',
      }}
    >
      {/* Left Panel: Conversation */}
      <Card sx={{ display: 'flex', flexDirection: 'column', minHeight: 620 }}>
        <CardContent
          sx={{
            p: { xs: 2.5, md: 3.5 },
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            gap: 2.5,
          }}
        >
          {/* Header */}
          <Stack direction="row" justifyContent="space-between" alignItems="flex-start" gap={2}>
            <Box>
              <Typography variant="h2" sx={{ fontSize: '1.85rem' }}>
                Ask Preksha
              </Typography>
              <Typography variant="caption">
                Grounded in {persona.name}&apos;s {formatINR(persona.availableBalance)} balance
              </Typography>
            </Box>
            <Stack direction="row" spacing={1}>
              <Button
                variant="outlined"
                size="small"
                startIcon={<HistoryRoundedIcon fontSize="small" />}
                sx={{ bgcolor: prekshaColors.warmIvory, py: 0.6, px: 1.75 }}
              >
                History ({messages.length})
              </Button>
              <Button
                variant="contained"
                size="small"
                startIcon={<AddRoundedIcon fontSize="small" />}
                onClick={() => dispatch(resetConversation(personaId))}
                sx={{ py: 0.6, px: 1.75 }}
              >
                New
              </Button>
            </Stack>
          </Stack>

          {/* Messages */}
          <Stack spacing={2} sx={{ flex: 1 }}>
            {messages.map((msg) => {
              if (msg.sender === 'user') {
                return (
                  <Box
                    key={msg.id}
                    sx={{
                      alignSelf: 'flex-end',
                      maxWidth: '82%',
                      bgcolor: prekshaColors.inkBlack,
                      color: prekshaColors.pureWhite,
                      borderRadius: 4,
                      px: 2.5,
                      py: 1.75,
                    }}
                  >
                    {msg.tag && (
                      <Typography
                        variant="caption"
                        sx={{ color: '#B8B6AE', display: 'block', mb: 0.35, fontSize: '0.7rem' }}
                      >
                        {msg.tag}
                      </Typography>
                    )}
                    <Typography variant="body2" sx={{ color: prekshaColors.pureWhite }}>
                      {msg.text}
                    </Typography>
                  </Box>
                );
              }

              const isUpdate = msg.variant === 'scenario-update';
              return (
                <Box
                  key={msg.id}
                  sx={{
                    alignSelf: 'flex-start',
                    width: '100%',
                    bgcolor: isUpdate ? prekshaColors.softLavender : prekshaColors.warmIvory,
                    border: `1px solid ${isUpdate ? 'transparent' : prekshaColors.sandBorder}`,
                    borderRadius: 4,
                    p: 2.25,
                  }}
                >
                  <Stack
                    direction="row"
                    justifyContent="space-between"
                    alignItems="center"
                    mb={0.75}
                  >
                    <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                      {msg.tag ?? 'Preksha'}
                    </Typography>
                    {isUpdate && msg.deltaLabel ? (
                      <Typography
                        className="mono"
                        sx={{ fontSize: '0.75rem', fontWeight: 600, color: prekshaColors.sagePositive }}
                      >
                        {msg.deltaLabel}
                      </Typography>
                    ) : (
                      <Chip
                        size="small"
                        icon={<VolumeUpOutlinedIcon sx={{ fontSize: 15 }} />}
                        label="Listen · सुनें"
                        sx={{
                          bgcolor: prekshaColors.pureWhite,
                          border: `1px solid ${prekshaColors.sandBorder}`,
                          height: 26,
                          fontSize: '0.72rem',
                        }}
                      />
                    )}
                  </Stack>

                  <Typography variant="body2" sx={{ color: prekshaColors.inkBlack }}>
                    {msg.text}
                  </Typography>

                  {msg.summaryLeft && msg.summaryRight && (
                    <Stack
                      direction="row"
                      justifyContent="space-between"
                      sx={{
                        mt: 1.5,
                        px: 1.75,
                        py: 1,
                        bgcolor: prekshaColors.pureWhite,
                        borderRadius: 2.5,
                      }}
                    >
                      <Typography className="mono" sx={{ fontSize: '0.78rem', color: prekshaColors.warmGrey }}>
                        {msg.summaryLeft}
                      </Typography>
                      <Typography className="mono" sx={{ fontSize: '0.78rem', fontWeight: 600 }}>
                        {msg.summaryRight}
                      </Typography>
                    </Stack>
                  )}
                </Box>
              );
            })}
          </Stack>

          {/* Voice Transcript Composer */}
          <Box sx={{ pt: 1 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={0.75}>
              <Typography variant="caption" sx={{ fontWeight: 600, color: prekshaColors.inkBlack }}>
                ● Editable voice transcript (tap to refine):
              </Typography>
              <Typography className="mono" variant="caption">
                {language === 'HI' ? 'Hindi' : language === 'HINGLISH' ? 'Hinglish' : 'English'} · 00:04
              </Typography>
            </Stack>

            <Box
              component="form"
              onSubmit={(e) => {
                e.preventDefault();
                handleSend();
              }}
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1,
                bgcolor: prekshaColors.warmIvory,
                border: `1px solid ${prekshaColors.sandBorder}`,
                borderRadius: 9999,
                pl: 2.25,
                pr: 0.75,
                py: 0.7,
              }}
            >
              <InputBase
                fullWidth
                value={draft}
                onChange={(e) => dispatch(setDraft(e.target.value))}
                placeholder="What if I extend the break to 4 months?"
                sx={{ fontSize: '0.9rem' }}
              />
              <IconButton
                aria-label="Record voice"
                sx={{
                  bgcolor: prekshaColors.softLavender,
                  color: prekshaColors.inkBlack,
                  width: 38,
                  height: 38,
                }}
              >
                <MicNoneRoundedIcon fontSize="small" />
              </IconButton>
              <Button type="submit" variant="contained" sx={{ px: 2.5, py: 0.9 }}>
                Send
              </Button>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Right Panel: Active Financial Scenario */}
      <Card sx={{ display: 'flex', flexDirection: 'column' }}>
        <CardContent
          sx={{
            p: { xs: 2.5, md: 3.5 },
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            gap: 2.5,
          }}
        >
          <Stack direction="row" justifyContent="space-between" alignItems="flex-start" gap={2}>
            <Box>
              <Typography variant="caption" sx={{ display: 'block', mb: 0.25 }}>
                Active financial scenario
              </Typography>
              <Typography variant="h3">
                {personaId === 'ananya'
                  ? `${breakDurationMonths}-month unpaid career break`
                  : 'Delayed client payment (+7 days)'}
              </Typography>
            </Box>
            <Button
              variant="contained"
              size="small"
              startIcon={<TuneRoundedIcon fontSize="small" />}
              onClick={() => dispatch(toggleExpenseReduction())}
              sx={{ whiteSpace: 'nowrap', py: 0.75 }}
            >
              {expenseReduction > 0
                ? `−${formatINR(expenseReduction)}/mo applied`
                : 'Apply −₹5,000/mo'}
            </Button>
          </Stack>

          {/* Two Summary Cards */}
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' },
              gap: 2,
            }}
          >
            <Box
              sx={{
                bgcolor: prekshaColors.inkBlack,
                color: prekshaColors.pureWhite,
                borderRadius: 4,
                p: 2.5,
              }}
            >
              <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mb: 0.5 }}>
                Estimated closing balance
              </Typography>
              <Typography
                className="tabular"
                sx={{
                  fontFamily: '"Bricolage Grotesque", sans-serif',
                  fontWeight: 600,
                  fontSize: '2.15rem',
                  lineHeight: 1.1,
                }}
              >
                {formatINR(adjustedClosing)}
              </Typography>
              <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mt: 0.75 }}>
                +{formatINR(improvement)} vs. {formatINR(baseClosing)} base
              </Typography>
            </Box>

            <Box
              sx={{
                bgcolor: prekshaColors.dustyMauve,
                borderRadius: 4,
                p: 2.5,
              }}
            >
              <Typography variant="caption" sx={{ color: prekshaColors.inkBlack, display: 'block', mb: 0.5 }}>
                Follow-up impact
              </Typography>
              <Typography
                className="tabular"
                sx={{
                  fontFamily: '"Bricolage Grotesque", sans-serif',
                  fontWeight: 600,
                  fontSize: '2.15rem',
                  lineHeight: 1.1,
                }}
              >
                {formatINR(adjustedMonthlySpend)}/mo
              </Typography>
              <Typography variant="caption" sx={{ color: prekshaColors.inkBlack, display: 'block', mt: 0.75 }}>
                Reduced from {formatINR(baseMonthlySpend)}/mo
              </Typography>
            </Box>
          </Box>

          {/* Chart */}
          <DualLineChart
            title="Baseline vs. Scenario Projection"
            legendPrimary={`Base (${formatINR(baseClosing)})`}
            legendSecondary={`Follow-up (${formatINR(adjustedClosing)})`}
            labels={labels}
            primarySeries={baseSeries}
            secondarySeries={adjustedSeries}
            height={210}
          />

          {/* Editable Assumptions & Monthly Cash Flow */}
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' },
              gap: 2,
            }}
          >
            <Box
              sx={{
                bgcolor: prekshaColors.warmIvory,
                borderRadius: 4,
                p: 2.25,
                border: `1px solid ${prekshaColors.sandBorder}`,
              }}
            >
              <Typography variant="subtitle2" mb={1.25}>
                Editable assumptions
              </Typography>
              <Stack spacing={1}>
                <Stack direction="row" justifyContent="space-between">
                  <Typography variant="caption">Starting balance</Typography>
                  <Typography className="mono" sx={{ fontSize: '0.78rem', fontWeight: 600 }}>
                    {formatINR(persona.availableBalance)}
                  </Typography>
                </Stack>
                <Stack direction="row" justifyContent="space-between">
                  <Typography variant="caption">Break length</Typography>
                  <Typography className="mono" sx={{ fontSize: '0.78rem', fontWeight: 600 }}>
                    {breakDurationMonths} months
                  </Typography>
                </Stack>
                <Stack direction="row" justifyContent="space-between">
                  <Typography variant="caption">Monthly spend</Typography>
                  <Typography
                    className="mono"
                    sx={{ fontSize: '0.78rem', fontWeight: 600, color: prekshaColors.sagePositive }}
                  >
                    {formatINR(adjustedMonthlySpend)}
                  </Typography>
                </Stack>
              </Stack>
            </Box>

            <Box
              sx={{
                bgcolor: prekshaColors.warmIvory,
                borderRadius: 4,
                p: 2.25,
                border: `1px solid ${prekshaColors.sandBorder}`,
              }}
            >
              <Typography variant="subtitle2" mb={1.25}>
                Monthly cash flow
              </Typography>
              <Stack spacing={1}>
                {[1, 2, 3].map((m) => (
                  <Stack key={m} direction="row" justifyContent="space-between">
                    <Typography variant="caption">Month {m}</Typography>
                    <Typography
                      className="mono"
                      sx={{
                        fontSize: '0.78rem',
                        fontWeight: 600,
                        color: m === 3 ? prekshaColors.sagePositive : prekshaColors.inkBlack,
                      }}
                    >
                      {formatINR(persona.availableBalance - adjustedMonthlySpend * m)}
                    </Typography>
                  </Stack>
                ))}
              </Stack>
            </Box>
          </Box>

          {/* Footer Formula Bar */}
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            justifyContent="space-between"
            alignItems={{ xs: 'flex-start', sm: 'center' }}
            spacing={1.5}
            sx={{ mt: 'auto', pt: 1 }}
          >
            <Box>
              <Typography variant="caption" sx={{ display: 'block' }}>
                Calculation
              </Typography>
              <Typography className="mono" sx={{ fontSize: '0.82rem', fontWeight: 600 }}>
                {formatINR(persona.availableBalance)} − ({breakDurationMonths} ×{' '}
                {formatINR(adjustedMonthlySpend)}) = {formatINR(adjustedClosing)}
              </Typography>
            </Box>
            <Button
              endIcon={<ArrowForwardRoundedIcon />}
              onClick={() => {
                dispatch(setExploreMode('look-ahead'));
                navigate('/explore');
              }}
              sx={{
                bgcolor: prekshaColors.softLavender,
                color: prekshaColors.inkBlack,
                '&:hover': { bgcolor: prekshaColors.dustyMauve },
              }}
            >
              Open in Look Ahead
            </Button>
          </Stack>
        </CardContent>
      </Card>
    </Box>
  );
}
