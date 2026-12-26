import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Card,
  CardContent,
  Divider,
  IconButton,
  InputBase,
  Stack,
  Typography,
} from '@mui/material';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import MicNoneRoundedIcon from '@mui/icons-material/MicNoneRounded';
import RestaurantOutlinedIcon from '@mui/icons-material/RestaurantOutlined';
import BeachAccessOutlinedIcon from '@mui/icons-material/BeachAccessOutlined';
import SavingsOutlinedIcon from '@mui/icons-material/SavingsOutlined';
import CalendarTodayOutlinedIcon from '@mui/icons-material/CalendarTodayOutlined';
import { FinancialDataStatus, RecentTransactions } from '@/components/FinancialDataPanels';
import { HeroDoodles, PrekshaEyeIllustration } from '@/components/PrekshaMark';
import { useFinancialData } from '@/context/FinancialData';
import { PERSONAS } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setDraft } from '@/store/conversationSlice';
import { setExploreMode } from '@/store/simulationSlice';
import { prekshaColors } from '@/theme';
import { formatINR, formatINRSigned } from '@/utils/format';

export function HomePage() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const languageMode = useAppSelector((s) => s.app.languageMode ?? 'auto');
  const { data, loading, error } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];
  const firstName = persona.name.split(' ')[0];
  const [question, setQuestion] = useState('');

  const handleAsk = (text?: string) => {
    const query = (text ?? question).trim();
    if (query) {
      dispatch(setDraft(query));
    }
    navigate('/ask');
  };

  if (loading || error || !data) return <FinancialDataStatus />;

  const balanceUnavailable = data.overview.available_balance_paise === null;
  const savingsPct =
    persona.monthlyIncome > 0
      ? `${((persona.monthlySurplus / persona.monthlyIncome) * 100).toFixed(1)}%`
      : null;
  const langLabel = languageMode === 'auto' ? 'your language' : LANGUAGE_OPTIONS.find((option) => option.code === language)?.label ?? 'English';

  const foresightItems =
    personaId === 'ananya'
      ? [
          {
            icon: RestaurantOutlinedIcon,
            text: '30% less on food delivery over 6 months leaves +₹6,300.',
          },
          {
            icon: BeachAccessOutlinedIcon,
            text: 'A 3-month unpaid break leaves ₹60,000 (or ₹75,000 if trimmed).',
          },
          {
            icon: SavingsOutlinedIcon,
            text: 'Saving ₹30,000/mo builds a 6-month cushion faster.',
          },
        ]
      : [
          {
            icon: CalendarTodayOutlinedIcon,
            text: 'A 7-day payment delay widens the funding gap to 12 days.',
          },
          {
            icon: SavingsOutlinedIcon,
            text: 'Setting aside ₹1,000/mo earlier keeps school fees covered.',
          },
          {
            icon: BeachAccessOutlinedIcon,
            text: 'Actual bank cash stays tracked separately from due dates.',
          },
        ];

  return (
    <Stack spacing={3}>
      {/* Centered Editorial Hero (v3) */}
      <Box
        sx={{
          position: 'relative',
          textAlign: 'center',
          pt: { xs: 2, md: 3.5 },
          pb: { xs: 1.5, md: 2.5 },
          overflow: 'hidden',
        }}
      >
        <HeroDoodles />

        <Box sx={{ position: 'relative', zIndex: 1, maxWidth: 640, mx: 'auto' }}>
          <PrekshaEyeIllustration />

          <Typography
            variant="h1"
            sx={{
              mt: 1.5,
              mb: 1,
              fontSize: { xs: '2.1rem', sm: '2.65rem', md: '3rem' },
              letterSpacing: '-0.025em',
            }}
          >
            Good morning, {firstName}.
          </Typography>

          <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
            Ask anything about your money — in{' '}
            <Box
              component="span"
              sx={{
                color: prekshaColors.inkBlack,
                fontWeight: 600,
                textDecoration: 'underline',
                textUnderlineOffset: '3px',
                textDecorationColor: prekshaColors.dustyMauve,
              }}
            >
              {langLabel}
            </Box>{' '}
            .
          </Typography>

          {/* Pill Composer */}
          <Box
            component="form"
            onSubmit={(e) => {
              e.preventDefault();
              handleAsk();
            }}
            sx={{
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              bgcolor: prekshaColors.pureWhite,
              border: `1px solid ${prekshaColors.sandBorder}`,
              borderRadius: 9999,
              pl: 2.75,
              pr: 0.75,
              py: 0.75,
              boxShadow: '0 6px 24px rgba(23,23,23,0.04)',
              maxWidth: 560,
              mx: 'auto',
            }}
          >
            <InputBase
              fullWidth
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask Preksha anything..."
              sx={{ fontSize: '0.94rem' }}
            />
            <IconButton
              aria-label="Voice input"
              onClick={() => navigate('/ask')}
              sx={{
                bgcolor: prekshaColors.softLavender,
                color: prekshaColors.inkBlack,
                width: 38,
                height: 38,
                '&:hover': { bgcolor: prekshaColors.lavenderBorder },
              }}
            >
              <MicNoneRoundedIcon fontSize="small" />
            </IconButton>
            <Button
              type="submit"
              variant="contained"
              startIcon={<AutoAwesomeOutlinedIcon sx={{ fontSize: 16 }} />}
              sx={{ px: 2.5, py: 0.95, whiteSpace: 'nowrap' }}
            >
              Ask
            </Button>
          </Box>

          {/* Subtle Underlined Starter Links */}
          <Stack
            direction="row"
            justifyContent="center"
            alignItems="center"
            flexWrap="wrap"
            gap={1.5}
            sx={{ mt: 2 }}
          >
            {persona.promptSuggestions.map((prompt, idx) => (
              <Stack key={prompt} direction="row" alignItems="center" spacing={1.5}>
                {idx > 0 && (
                  <Typography variant="caption" sx={{ color: prekshaColors.mutedGrey }}>
                    ·
                  </Typography>
                )}
                <Typography
                  component="button"
                  type="button"
                  variant="caption"
                  onClick={() => handleAsk(prompt)}
                  sx={{
                    background: 'none',
                    border: 'none',
                    p: 0,
                    cursor: 'pointer',
                    color: prekshaColors.warmGrey,
                    textDecoration: 'underline',
                    textUnderlineOffset: '3px',
                    textDecorationColor: prekshaColors.sandBorder,
                    fontFamily: 'inherit',
                    '&:hover': {
                      color: prekshaColors.inkBlack,
                      textDecorationColor: prekshaColors.inkBlack,
                    },
                  }}
                >
                  {prompt}
                </Typography>
              </Stack>
            ))}
          </Stack>
        </Box>
      </Box>

      {/* 4 Equal KPI Cards Row */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr', lg: 'repeat(4, 1fr)' },
          gap: 2,
        }}
      >
        {/* Available Balance — Soft Lavender Gradient */}
        <Card
          sx={{
            background: 'linear-gradient(135deg, #FFFFFF 0%, #F1E8F4 100%)',
            borderColor: prekshaColors.lavenderBorder,
          }}
        >
          <CardContent sx={{ p: 2.75 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.25}>
              <Typography variant="caption" sx={{ fontWeight: 500, color: prekshaColors.inkBlack }}>
                Available balance
              </Typography>
              <Typography className="mono" variant="caption" sx={{ fontSize: '0.72rem' }}>
                {persona.runwayMonths !== '—' ? `${persona.runwayMonths} runway` : data.overview.as_of}
              </Typography>
            </Stack>
            <Typography
              className="tabular"
              sx={{
                fontFamily: '"Fira Code", monospace',
                fontWeight: 600,
                fontSize: { xs: '1.85rem', md: '2rem' },
                lineHeight: 1.15,
              }}
            >
              {balanceUnavailable ? 'Unavailable' : formatINR(persona.availableBalance)}
            </Typography>
            <Typography variant="caption" sx={{ display: 'block', mt: 0.75 }}>
              {data.overview.balance_data_complete
                ? 'Latest reconciled balance'
                : 'Partial account balance coverage'}
            </Typography>
          </CardContent>
        </Card>

        {/* Income received */}
        <Card>
          <CardContent sx={{ p: 2.75 }}>
            <Typography variant="caption" sx={{ display: 'block', mb: 1.25 }}>
              Income received
            </Typography>
            <Typography
              className="tabular"
              sx={{
                fontFamily: '"Fira Code", monospace',
                fontWeight: 600,
                fontSize: { xs: '1.85rem', md: '2rem' },
                lineHeight: 1.15,
              }}
            >
              {formatINR(persona.monthlyIncome)}
            </Typography>
            <Typography variant="caption" sx={{ display: 'block', mt: 0.75 }}>
              {persona.monthlyIncomeNote}
            </Typography>
          </CardContent>
        </Card>

        {/* Monthly expenditure */}
        <Card>
          <CardContent sx={{ p: 2.75 }}>
            <Typography variant="caption" sx={{ display: 'block', mb: 1.25 }}>
              Monthly expenditure
            </Typography>
            <Typography
              className="tabular"
              sx={{
                fontFamily: '"Fira Code", monospace',
                fontWeight: 600,
                fontSize: { xs: '1.85rem', md: '2rem' },
                lineHeight: 1.15,
              }}
            >
              {formatINR(persona.monthlyExpense)}
            </Typography>
            <Typography variant="caption" sx={{ display: 'block', mt: 0.75 }}>
              {persona.monthlyExpenseNote}
            </Typography>
          </CardContent>
        </Card>

        {/* Monthly net cash flow (Ink Black) */}
        <Card sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite, borderColor: 'transparent' }}>
          <CardContent sx={{ p: 2.75 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.25}>
              <Typography variant="caption" sx={{ color: '#C4C2BA' }}>
                Monthly net cash flow
              </Typography>
              {savingsPct && (
                <Typography className="mono" variant="caption" sx={{ color: '#C4C2BA', fontSize: '0.72rem' }}>
                  {savingsPct}
                </Typography>
              )}
            </Stack>
            <Typography
              className="tabular"
              sx={{
                fontFamily: '"Fira Code", monospace',
                fontWeight: 600,
                fontSize: { xs: '1.85rem', md: '2rem' },
                lineHeight: 1.15,
              }}
            >
              {formatINRSigned(persona.monthlySurplus)}
            </Typography>
            <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mt: 0.75 }}>
              {persona.savingsRateLabel}
            </Typography>
          </CardContent>
        </Card>
      </Box>

      {/* 3-Column Bottom Bento Row */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.35fr) minmax(0, 0.9fr) minmax(0, 1.15fr)' },
          gap: 2.5,
        }}
      >
        {/* 1. Foresight by Preksha */}
        <Card sx={{ background: 'linear-gradient(180deg, #F6F0F8 0%, #FFFFFF 100%)', borderColor: prekshaColors.lavenderBorder }}>
          <CardContent sx={{ p: 3 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Stack direction="row" alignItems="center" spacing={0.85}>
                <AutoAwesomeOutlinedIcon sx={{ fontSize: 18, color: prekshaColors.dustyMauve }} />
                <Typography variant="h4">Foresight by Preksha</Typography>
              </Stack>
              <Typography
                component={Link}
                to="/explore"
                variant="caption"
                sx={{
                  color: prekshaColors.inkBlack,
                  textDecoration: 'underline',
                  textUnderlineOffset: '3px',
                }}
              >
                See full forecast
              </Typography>
            </Stack>

            <Stack spacing={1.25}>
              {foresightItems.map((item) => {
                const Icon = item.icon;
                return (
                  <Stack
                    key={item.text}
                    direction="row"
                    alignItems="center"
                    spacing={1.5}
                    sx={{
                      bgcolor: prekshaColors.pureWhite,
                      border: `1px solid ${prekshaColors.sandBorder}`,
                      borderRadius: 3.5,
                      px: 2,
                      py: 1.5,
                    }}
                  >
                    <Box
                      sx={{
                        width: 34,
                        height: 34,
                        borderRadius: 9999,
                        bgcolor: prekshaColors.softLavender,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexShrink: 0,
                      }}
                    >
                      <Icon sx={{ fontSize: 17, color: prekshaColors.inkBlack }} />
                    </Box>
                    <Typography variant="body2" sx={{ fontSize: '0.84rem' }}>
                      {item.text}
                    </Typography>
                  </Stack>
                );
              })}
            </Stack>
          </CardContent>
        </Card>

        {/* 2. Something to think about */}
        <Card sx={{ bgcolor: prekshaColors.surfaceLow, display: 'flex', flexDirection: 'column' }}>
          <CardContent
            sx={{
              p: 3,
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              gap: 2.5,
            }}
          >
            <Box>
              <Stack direction="row" alignItems="center" spacing={0.85} mb={1.5}>
                <AutoAwesomeOutlinedIcon sx={{ fontSize: 18, color: prekshaColors.dustyMauve }} />
                <Typography variant="h4">Something to think about</Typography>
              </Stack>
              <Typography variant="body2" color="text.secondary" sx={{ lineHeight: 1.6 }}>
                {personaId === 'ananya' ? (
                  <>
                    Food delivery averaged <strong>₹3,500/mo</strong> over 6 months. Trimming 30%
                    could retain{' '}
                    <Box component="span" sx={{ color: prekshaColors.sagePositive, fontWeight: 600 }}>
                      +₹6,300
                    </Box>
                    .
                  </>
                ) : (
                  <>
                    Setting aside <strong>₹1,000/mo</strong> over the prior 3 months would have
                    covered your school-fee due date gap without borrowing.
                  </>
                )}
              </Typography>
            </Box>

            <Button
              variant="outlined"
              fullWidth
              onClick={() => {
                dispatch(setExploreMode('look-back'));
                navigate('/explore');
              }}
              sx={{ py: 1 }}
            >
              Explore this scenario
            </Button>
          </CardContent>
        </Card>

        {/* 3. Upcoming Obligations (Live API Data) */}
        <Card sx={{ display: 'flex', flexDirection: 'column' }}>
          <CardContent
            sx={{
              p: 3,
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Stack direction="row" justifyContent="space-between" alignItems="baseline" mb={2}>
              <Typography variant="h4">Upcoming obligations</Typography>
              <Typography className="mono" sx={{ fontSize: '0.88rem', fontWeight: 500 }}>
                {formatINR(persona.upcomingTotal)}
              </Typography>
            </Stack>

            <Stack spacing={0} sx={{ flex: 1 }}>
              {persona.upcomingObligations.slice(0, 4).map((item, idx, arr) => (
                <Box key={item.id}>
                  <Stack
                    direction="row"
                    justifyContent="space-between"
                    alignItems="center"
                    sx={{ py: 1.35 }}
                  >
                    <Typography variant="body2" sx={{ pr: 1.5, minWidth: 0 }} noWrap>
                      <Box component="span" sx={{ fontWeight: 500 }}>
                        {item.title}
                      </Box>
                      <Box component="span" sx={{ color: prekshaColors.mutedGrey, ml: 0.75, fontSize: '0.78rem' }}>
                        · {item.dayLabel} {item.monthLabel}
                      </Box>
                    </Typography>
                    <Typography
                      className="mono"
                      sx={{
                        fontSize: '0.82rem',
                        fontWeight: 500,
                        flexShrink: 0,
                        color: item.isAnticipated
                          ? prekshaColors.sagePositive
                          : prekshaColors.inkBlack,
                      }}
                    >
                      {item.amount > 0 ? formatINRSigned(item.amount) : formatINR(Math.abs(item.amount))}
                    </Typography>
                  </Stack>
                  {idx < arr.length - 1 && <Divider />}
                </Box>
              ))}
              {persona.upcomingObligations.length === 0 && (
                <Typography variant="caption" sx={{ py: 2 }}>
                  No scheduled obligations in the next 30 days.
                </Typography>
              )}
            </Stack>

            <Button
              variant="contained"
              fullWidth
              onClick={() => {
                dispatch(setExploreMode('look-ahead'));
                navigate('/explore');
              }}
              sx={{ mt: 2.5, py: 1.05 }}
            >
              Simulate an upcoming expense
            </Button>
          </CardContent>
        </Card>
      </Box>

      {/* Live Account Transactions from GET /users/{id}/transactions */}
      <RecentTransactions />
    </Stack>
  );
}
