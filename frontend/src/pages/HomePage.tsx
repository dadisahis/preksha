import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Card,
  CardContent,
  IconButton,
  InputBase,
  Stack,
  Typography,
} from '@mui/material';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import HelpOutlineRoundedIcon from '@mui/icons-material/HelpOutlineRounded';
import MicNoneRoundedIcon from '@mui/icons-material/MicNoneRounded';
import { FinancialDataStatus, RecentTransactions } from '@/components/FinancialDataPanels';
import { HomeScenarioSkeletons, WorkspaceLoader } from '@/components/LoadingStates';
import { HeroDoodles, PrekshaEyeIllustration } from '@/components/PrekshaMark';
import { useFinancialData } from '@/context/FinancialData';
import { PERSONAS } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setDraft } from '@/store/conversationSlice';
import { prekshaColors } from '@/theme';
import { formatINR, formatINRSigned } from '@/utils/format';

export function HomePage() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const languageMode = useAppSelector((s) => s.app.languageMode ?? 'auto');
  const { data, recommendations, recommendationsLoading, loading, error } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];
  const firstName = persona.name.split(' ')[0];
  const hour = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', hour: 'numeric', hourCycle: 'h23' }).format(new Date()));
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening';
  const [question, setQuestion] = useState('');
  const [questionPage, setQuestionPage] = useState(0);

  const handleAsk = (text?: string) => {
    const query = (text ?? question).trim();
    if (query) {
      dispatch(setDraft(query));
      navigate('/ask', { state: { autoSubmit: true } });
      return;
    }
    navigate('/ask');
  };

  if (loading) return <WorkspaceLoader title="Opening your overview" subtitle="Bringing your financial picture together..." />;
  if (error || !data) return <FinancialDataStatus />;

  const balanceUnavailable = data.overview.available_balance_paise === null;
  const savingsPct =
    persona.monthlyIncome > 0
      ? `${((persona.monthlySurplus / persona.monthlyIncome) * 100).toFixed(1)}%`
      : null;
  const langLabel = languageMode === 'auto' ? 'your language' : LANGUAGE_OPTIONS.find((option) => option.code === language)?.label ?? 'English';

  const suggestedScenarios = recommendations?.items.slice(0, 3) ?? [];
  const visibleQuestions = persona.questionIdeas.slice(questionPage * 4, questionPage * 4 + 4);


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
            {greeting}, {firstName}.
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
                ? `Recorded balance as of ${data.overview.as_of}`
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

      {/* Supporting cards */}
      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'repeat(2, minmax(0, 1fr))' },
          gap: 2.5,
        }}
      >
        {/* Explore suggestions reuse the initial recommendation request. */}
        <Card sx={{ background: 'linear-gradient(180deg, #F6F0F8 0%, #FFFFFF 100%)', borderColor: prekshaColors.lavenderBorder }}>
          <CardContent sx={{ p: 3 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Stack direction="row" alignItems="center" spacing={0.85}>
                <AutoAwesomeOutlinedIcon sx={{ fontSize: 18, color: prekshaColors.dustyMauve }} />
                <Typography variant="h4">Scenarios to explore</Typography>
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
                Explore decisions
              </Typography>
            </Stack>

            {recommendationsLoading ? <HomeScenarioSkeletons /> : suggestedScenarios.length ? <Stack spacing={1.25}>
              <Typography variant="caption">Based on your recorded spending</Typography>
              {suggestedScenarios.map((item) => (
                  <Stack
                    key={item.key}
                    component="button"
                    type="button"
                    onClick={() => navigate('/explore')}
                    direction="row"
                    alignItems="center"
                    spacing={1.5}
                    sx={{
                      bgcolor: prekshaColors.pureWhite,
                      border: `1px solid ${prekshaColors.sandBorder}`,
                      borderRadius: 3.5,
                      px: 2,
                      py: 1.5,
                      width: '100%',
                      textAlign: 'left',
                      cursor: 'pointer',
                      fontFamily: 'inherit',
                      '&:hover': { borderColor: prekshaColors.dustyMauve },
                      '&:focus-visible': { outline: `2px solid ${prekshaColors.dustyMauve}`, outlineOffset: 2 },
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
                      <AutoAwesomeOutlinedIcon sx={{ fontSize: 17, color: prekshaColors.inkBlack }} />
                    </Box>
                    <Box sx={{ minWidth: 0 }}>
                      <Typography variant="body2" sx={{ fontSize: '0.84rem' }}>{item.title}</Typography>
                      <Typography variant="caption" sx={{ display: 'block', mt: .35 }}>{item.rationale}</Typography>
                    </Box>
                  </Stack>
              ))}
            </Stack> : <Stack spacing={1.3}>
              <Typography variant="body2" color="text.secondary">{data.transactions.length ? 'Scenario suggestions will appear here when available. You can also create your own experiment in Explore.' : 'Add a statement to explore scenarios based on your own history.'}</Typography>
              <Button component={Link} to={data.transactions.length ? '/explore' : '/transactions/upload'} variant="outlined" sx={{ alignSelf: 'flex-start' }}>
                {data.transactions.length ? 'Open Explore' : 'Upload a statement'}
              </Button>
            </Stack>}
          </CardContent>
        </Card>

        {/* Persona-specific question ideas lead into Ask Preksha. */}
        <Card sx={{ background: 'linear-gradient(180deg, #F6F0F8 0%, #FFFFFF 100%)', borderColor: prekshaColors.lavenderBorder }}>
          <CardContent sx={{ p: 3 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Stack direction="row" alignItems="center" spacing={0.85}>
                <HelpOutlineRoundedIcon sx={{ fontSize: 18, color: prekshaColors.dustyMauve }} />
                <Typography variant="h4">Questions to explore</Typography>
              </Stack>
              <Typography component="button" type="button" variant="caption" onClick={() => setQuestionPage((page) => (page + 1) % 2)} sx={{ p: 0, border: 0, bgcolor: 'transparent', color: prekshaColors.inkBlack, textDecoration: 'underline', textUnderlineOffset: '3px', whiteSpace: 'nowrap', cursor: 'pointer', fontFamily: 'inherit', '&:focus-visible': { outline: `2px solid ${prekshaColors.dustyMauve}`, outlineOffset: 2 } }}>
                More ideas
              </Typography>
            </Stack>
            <Stack spacing={1.25}>
              <Typography variant="caption">Ideas for {firstName} to ask Preksha</Typography>
              {visibleQuestions.map((item) => (
                <Stack
                  key={item.text}
                  component="button"
                  type="button"
                  onClick={() => handleAsk(item.text)}
                  direction="row"
                  alignItems="center"
                  spacing={1.5}
                  sx={{
                    width: '100%',
                    textAlign: 'left',
                    bgcolor: prekshaColors.pureWhite,
                    border: '1px solid',
                    borderColor: prekshaColors.sandBorder,
                    borderRadius: 3.5,
                    px: 2,
                    py: 1.5,
                    cursor: 'pointer',
                    fontFamily: 'inherit',
                    '&:hover': { borderColor: prekshaColors.dustyMauve },
                    '&:focus-visible': { outline: '2px solid', outlineColor: prekshaColors.dustyMauve, outlineOffset: 2 },
                  }}
                >
                  <Box sx={{ width: 34, height: 34, borderRadius: 9999, bgcolor: prekshaColors.softLavender, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                    <HelpOutlineRoundedIcon sx={{ fontSize: 17, color: prekshaColors.inkBlack }} />
                  </Box>
                  <Box sx={{ minWidth: 0 }}>
                    <Typography variant="body2" sx={{ fontSize: '0.84rem' }}>{item.text}</Typography>
                    <Typography variant="caption" sx={{ display: 'block', mt: .35 }}>{item.kind}</Typography>
                  </Box>
                </Stack>
              ))}
            </Stack>
          </CardContent>
        </Card>
      </Box>

      {/* Recent transactions share the Transactions table presentation. */}
      <RecentTransactions />
    </Stack>
  );
}
