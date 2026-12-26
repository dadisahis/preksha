import { useFinancialData } from '@/context/FinancialData';
import { FinancialDataStatus, RecentTransactions } from '@/components/FinancialDataPanels';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  IconButton,
  InputBase,
  Stack,
  Typography,
} from '@mui/material';
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded';
import NorthEastRoundedIcon from '@mui/icons-material/NorthEastRounded';
import MicNoneRoundedIcon from '@mui/icons-material/MicNoneRounded';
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
  const { data, loading, error } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];
  const [question, setQuestion] = useState('');

  const handleAsk = (text?: string) => {
    const query = (text ?? question).trim();
    if (query) {
      dispatch(setDraft(query));
    }
    navigate('/ask');
  };

  if (loading || error || !data) return <FinancialDataStatus />;

  return (
    <Stack spacing={3}>
      {/* Top Row: Hero Greeting + Available Balance Card */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.85fr) minmax(300px, 1fr)' },
          gap: 3,
        }}
      >
        {/* Hero Card */}
        <Card sx={{ bgcolor: prekshaColors.pureWhite }}>
          <CardContent sx={{ p: { xs: 3, md: 4.5 } }}>
            <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', mb: 1.5 }}>
              {persona.greetingDate} · {persona.profileLabel}
            </Typography>
            <Typography
              variant="h1"
              sx={{
                fontSize: { xs: '2rem', sm: '2.5rem', md: '2.85rem' },
                mb: 4,
                maxWidth: '18ch',
              }}
            >
              Good morning, {persona.name}. Every little decision shapes your tomorrow.
            </Typography>

            <Stack
              direction="row"
              justifyContent="space-between"
              alignItems="center"
              sx={{ mb: 1 }}
            >
              <Typography variant="subtitle2">Ask Preksha anything</Typography>
              <Typography variant="caption">English, हिन्दी, or Hinglish</Typography>
            </Stack>

            {/* Input Bar */}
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
                bgcolor: prekshaColors.warmIvory,
                border: `1px solid ${prekshaColors.sandBorder}`,
                borderRadius: 9999,
                pl: 2.5,
                pr: 0.75,
                py: 0.75,
                mb: 2,
              }}
            >
              <InputBase
                fullWidth
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder={
                  personaId === 'ananya'
                    ? 'Ask about a career break, food delivery, or an upcoming EMI...'
                    : 'Ask about a delayed client payment, school fees, or EMI...'
                }
                sx={{ fontSize: '0.92rem' }}
              />
              <IconButton
                aria-label="Voice input"
                onClick={() => navigate('/ask')}
                sx={{
                  bgcolor: prekshaColors.softLavender,
                  color: prekshaColors.inkBlack,
                  width: 40,
                  height: 40,
                  '&:hover': { bgcolor: prekshaColors.dustyMauve },
                }}
              >
                <MicNoneRoundedIcon fontSize="small" />
              </IconButton>
              <Button
                type="submit"
                variant="contained"
                endIcon={<ArrowForwardRoundedIcon />}
                sx={{ whiteSpace: 'nowrap', px: 2.75, py: 1.1 }}
              >
                Ask Preksha
              </Button>
            </Box>

            {/* Prompt Chips */}
            <Stack direction="row" flexWrap="wrap" gap={1}>
              {persona.promptSuggestions.map((prompt, idx) => (
                <Chip
                  key={prompt}
                  label={prompt}
                  onClick={() => handleAsk(prompt)}
                  icon={idx === 0 ? <NorthEastRoundedIcon fontSize="small" /> : undefined}
                  sx={{
                    bgcolor: idx === 0 ? prekshaColors.softLavender : prekshaColors.warmIvory,
                    border: `1px solid ${idx === 0 ? 'transparent' : prekshaColors.sandBorder}`,
                    color: prekshaColors.inkBlack,
                    height: 34,
                    px: 0.5,
                    '& .MuiChip-icon': { color: prekshaColors.inkBlack },
                    '&:hover': { bgcolor: prekshaColors.softLavender },
                  }}
                />
              ))}
            </Stack>
          </CardContent>
        </Card>

        {/* Available Balance Card (Dusty Mauve Editorial Card) */}
        <Card
          sx={{
            bgcolor: prekshaColors.dustyMauve,
            borderColor: 'transparent',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <CardContent
            sx={{
              p: { xs: 3, md: 3.5 },
              height: '100%',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              gap: 3,
            }}
          >
            <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
              <Box>
                <Typography
                  variant="caption"
                  sx={{ color: prekshaColors.inkBlack, fontWeight: 600, display: 'block', mb: 0.75 }}
                >
                  {personaId === 'ananya' ? 'Available bank balance' : 'Confirmed cash balance'}
                </Typography>
                <Typography
                  className="tabular"
                  sx={{
                    fontFamily: '"Bricolage Grotesque", sans-serif',
                    fontWeight: 600,
                    fontSize: { xs: '2.2rem', md: '2.65rem' },
                    lineHeight: 1.05,
                    letterSpacing: '-0.03em',
                    color: prekshaColors.inkBlack,
                  }}
                >
                  {data.overview.available_balance_paise === null ? 'Unavailable' : formatINR(persona.availableBalance)}
                </Typography>
                <Typography
                  className="mono"
                  sx={{ fontSize: '0.78rem', mt: 1, color: prekshaColors.inkBlack }}
                >
                  {formatINRSigned(persona.monthlySurplus)} net cash movement
                </Typography>
              </Box>
              <Box
                component="img"
                src={persona.avatar}
                alt={persona.name}
                sx={{
                  width: 68,
                  height: 68,
                  borderRadius: 4,
                  objectFit: 'cover',
                  border: `2px solid rgba(255,255,255,0.65)`,
                }}
              />
            </Stack>

            <Box
              sx={{
                bgcolor: prekshaColors.pureWhite,
                borderRadius: 4,
                p: 2.25,
              }}
            >
              <Stack direction="row" justifyContent="space-between" alignItems="baseline" mb={0.75}>
                <Typography variant="caption" sx={{ fontWeight: 600 }}>
                  Financial runway
                </Typography>
                <Typography
                  className="tabular"
                  sx={{
                    fontFamily: '"Bricolage Grotesque", sans-serif',
                    fontWeight: 600,
                    fontSize: '1.1rem',
                    color:
                      personaId === 'ananya'
                        ? prekshaColors.sagePositive
                        : prekshaColors.terracottaWarn,
                  }}
                >
                  {persona.runwayMonths}
                </Typography>
              </Stack>
              <Typography variant="caption" sx={{ display: 'block', lineHeight: 1.45 }}>
                {persona.runwayNote}
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Box>

      {/* Bottom Row: Metrics + Insights (left) & Upcoming Obligations (right) */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.5fr) minmax(320px, 1fr)' },
          gap: 3,
        }}
      >
        <Stack spacing={3}>
          {/* 3 Metric Cards */}
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr', sm: 'repeat(3, 1fr)' },
              gap: 2,
            }}
          >
            <Card>
              <CardContent sx={{ p: 2.75 }}>
                <Typography variant="caption" sx={{ display: 'block', mb: 1 }}>
                  Income received
                </Typography>
                <Typography
                  className="tabular"
                  sx={{
                    fontFamily: '"Bricolage Grotesque", sans-serif',
                    fontWeight: 600,
                    fontSize: '1.75rem',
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

            <Card>
              <CardContent sx={{ p: 2.75 }}>
                <Typography variant="caption" sx={{ display: 'block', mb: 1 }}>
                  Monthly expenditure
                </Typography>
                <Typography
                  className="tabular"
                  sx={{
                    fontFamily: '"Bricolage Grotesque", sans-serif',
                    fontWeight: 600,
                    fontSize: '1.75rem',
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

            <Card sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite }}>
              <CardContent sx={{ p: 2.75 }}>
                <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mb: 1 }}>
                  Monthly net cash flow
                </Typography>
                <Typography
                  className="tabular"
                  sx={{
                    fontFamily: '"Bricolage Grotesque", sans-serif',
                    fontWeight: 600,
                    fontSize: '1.75rem',
                    lineHeight: 1.15,
                    color: prekshaColors.pureWhite,
                  }}
                >
                  {formatINR(persona.monthlySurplus)}
                </Typography>
                <Typography variant="caption" sx={{ color: '#C4C2BA', display: 'block', mt: 0.75 }}>
                  {persona.savingsRateLabel}
                </Typography>
              </CardContent>
            </Card>
          </Box>

          {/* Scenario previews */}
          <Card>
            <CardContent sx={{ p: { xs: 2.75, md: 3.5 } }}>
              <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2.25}>
                <Typography variant="h4">Scenario previews</Typography>
                <Typography variant="caption" sx={{ fontWeight: 600 }}>
                  Illustrative examples
                </Typography>
              </Stack>

              <Box
                sx={{
                  display: 'grid',
                  gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' },
                  gap: 2,
                }}
              >
                <Box
                  sx={{
                    bgcolor: prekshaColors.softLavender,
                    borderRadius: 4,
                    p: 2.5,
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    gap: 2,
                  }}
                >
                  <Box>
                    <Typography variant="caption" sx={{ color: prekshaColors.inkBlack, fontWeight: 600, display: 'block', mb: 0.75 }}>
                      Past 6 months · Look Back
                    </Typography>
                    <Typography variant="body2">
                      {personaId === 'ananya' ? (
                        <>
                          Reducing your food delivery expenses by 30% over the past six months could
                          have left you with <strong>₹6,300</strong> more.
                        </>
                      ) : (
                        <>
                          Setting aside <strong>₹1,000/mo</strong> over the last 3 months would have
                          kept your 15th balance positive during school fees.
                        </>
                      )}
                    </Typography>
                  </Box>
                  <Button
                    variant="contained"
                    endIcon={<ArrowForwardRoundedIcon />}
                    onClick={() => {
                      dispatch(setExploreMode('look-back'));
                      navigate('/explore');
                    }}
                    sx={{ alignSelf: 'flex-start' }}
                  >
                    Explore this scenario
                  </Button>
                </Box>

                <Box
                  sx={{
                    bgcolor: prekshaColors.warmIvory,
                    border: `1px solid ${prekshaColors.sandBorder}`,
                    borderRadius: 4,
                    p: 2.5,
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    gap: 2,
                  }}
                >
                  <Box>
                    <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', mb: 0.75 }}>
                      Forward runway · Look Ahead
                    </Typography>
                    <Typography variant="body2">
                      {personaId === 'ananya' ? (
                        <>
                          Your current cushion supports a 3-month unpaid break with{' '}
                          <strong>₹60,000</strong> left — or <strong>₹75,000</strong> if you trim
                          ₹5,000/mo.
                        </>
                      ) : (
                        <>
                          If your ₹18,000 client payment slips from the 20th to the 27th, your
                          funding gap grows from <strong>5 days</strong> to{' '}
                          <strong>12 days</strong>.
                        </>
                      )}
                    </Typography>
                  </Box>
                  <Button
                    variant="outlined"
                    endIcon={<NorthEastRoundedIcon fontSize="small" />}
                    onClick={() => {
                      dispatch(setExploreMode('look-ahead'));
                      navigate('/explore');
                    }}
                    sx={{ alignSelf: 'flex-start' }}
                  >
                    Test in Explore
                  </Button>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Stack>

        {/* Upcoming Obligations Card */}
        <Card sx={{ display: 'flex', flexDirection: 'column' }}>
          <CardContent
            sx={{
              p: { xs: 2.75, md: 3.5 },
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Stack direction="row" justifyContent="space-between" alignItems="flex-start" mb={2.5}>
              <Box>
                <Typography variant="h4">Upcoming obligations</Typography>
                <Typography variant="caption">Next 30 days · Scheduled</Typography>
              </Box>
              <Typography
                className="tabular"
                sx={{
                  fontFamily: '"Bricolage Grotesque", sans-serif',
                  fontWeight: 600,
                  fontSize: '1.1rem',
                }}
              >
                {formatINR(persona.upcomingTotal)}
              </Typography>
            </Stack>

            <Stack spacing={0} sx={{ flex: 1 }}>
              {persona.upcomingObligations.map((item, idx) => (
                <Box key={item.id}>
                  <Stack
                    direction="row"
                    alignItems="center"
                    spacing={1.75}
                    sx={{
                      py: 1.75,
                      px: item.isFundingGapTrigger ? 1.5 : 0,
                      mx: item.isFundingGapTrigger ? -1.5 : 0,
                      borderRadius: 3,
                      bgcolor: item.isFundingGapTrigger
                        ? prekshaColors.terracottaTint
                        : 'transparent',
                    }}
                  >
                    <Box
                      sx={{
                        width: 44,
                        height: 44,
                        borderRadius: 3,
                        bgcolor: item.isFundingGapTrigger
                          ? prekshaColors.pureWhite
                          : prekshaColors.warmIvory,
                        border: `1px solid ${prekshaColors.sandBorder}`,
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexShrink: 0,
                      }}
                    >
                      <Typography sx={{ fontWeight: 600, fontSize: '0.82rem', lineHeight: 1 }}>
                        {item.dayLabel}
                      </Typography>
                      {item.monthLabel && (
                        <Typography variant="caption" sx={{ fontSize: '0.65rem', lineHeight: 1.1 }}>
                          {item.monthLabel}
                        </Typography>
                      )}
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 0 }}>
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
                      <Typography variant="caption" noWrap sx={{ display: 'block' }}>
                        {item.subtitle}
                      </Typography>
                    </Box>
                    <Typography
                      className="mono"
                      sx={{
                        fontSize: '0.85rem',
                        fontWeight: 600,
                        color: item.isAnticipated
                          ? prekshaColors.sagePositive
                          : item.isFundingGapTrigger
                            ? prekshaColors.terracottaDark
                            : prekshaColors.inkBlack,
                      }}
                    >
                      {item.amount > 0 ? formatINRSigned(item.amount) : formatINR(Math.abs(item.amount))}
                    </Typography>
                  </Stack>
                  {idx < persona.upcomingObligations.length - 1 && <Divider />}
                </Box>
              ))}
            </Stack>

            <Button
              variant="contained"
              fullWidth
              endIcon={<ArrowForwardRoundedIcon />}
              onClick={() => {
                dispatch(setExploreMode('look-ahead'));
                navigate('/explore');
              }}
              sx={{ mt: 3, py: 1.3 }}
            >
              Simulate an upcoming expense
            </Button>
          </CardContent>
        </Card>
      </Box>
      <RecentTransactions />
    </Stack>
  );
}
