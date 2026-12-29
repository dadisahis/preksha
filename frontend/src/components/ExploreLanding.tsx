import { useEffect, useRef, useState } from 'react';
import { Alert, Box, Button, Chip, IconButton, InputBase, Stack, Typography } from '@mui/material';
import ArrowUpwardRounded from '@mui/icons-material/ArrowUpwardRounded';
import TuneRounded from '@mui/icons-material/TuneRounded';
import HistoryRounded from '@mui/icons-material/HistoryRounded';
import AutoAwesomeRounded from '@mui/icons-material/AutoAwesomeRounded';
import { useNavigate } from 'react-router-dom';
import { VoiceInput } from '@/components/VoiceInput';
import { getRecommendations, executeScenario, type ExploreRecommendations, type ScenarioRecommendation } from '@/api/lookBack';
import {
  getLookAheadRecommendations,
  type LookAheadRecommendation,
  type LookAheadRecommendations,
} from '@/api/lookAhead';
import { money, shortDate } from '@/components/LookBackResults';
import { useAppDispatch, useAppSelector } from '@/store';
import { openedScenario, forgetScenario } from '@/store/exploreSlice';
import { sendConversationTurn } from '@/api/conversation';
import { addMessage, resetConversation } from '@/store/conversationSlice';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { prekshaColors as c } from '@/theme';
import { ExploreRecommendationSkeletons } from '@/components/LoadingStates';
import { useTranslation } from 'react-i18next';

export function ExploreLanding({ user, name, accountCount, asOf }: {
  user: string; name: string; accountCount: number; asOf: string;
}) {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const persona = useAppSelector(state => state.app.personaId);
  const mode = useAppSelector(state => state.app.languageMode);
  const language = useAppSelector(state => state.app.language);
  const lang = LANGUAGE_OPTIONS.find(option => option.code === language) ?? LANGUAGE_OPTIONS[0];
  const { t } = useTranslation();
  const [data, setData] = useState<ExploreRecommendations | null>(null);
  const [lookAheadData, setLookAheadData] = useState<LookAheadRecommendations | null>(null);
  const [pending, setPending] = useState(true);
  const [lookAheadPending, setLookAheadPending] = useState(true);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState('');
  const [filter, setFilter] = useState('all');
  const [question, setQuestion] = useState('');
  const [voiceBusy, setVoiceBusy] = useState(false);
  const execution = useRef<AbortController | null>(null);
  useEffect(() => () => execution.current?.abort(), []);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const abort = new AbortController();
    setData(null); setLookAheadData(null); setPending(true); setLookAheadPending(true); setError('');
    void getRecommendations(user, asOf, lang.locale, abort.signal, lang.scriptStyle).then(result => {
      if (!abort.signal.aborted) setData(result);
    }).catch((cause: unknown) => {
      if (!abort.signal.aborted && !(cause instanceof DOMException && cause.name === 'AbortError')) {
        setError(cause instanceof Error ? cause.message : t('explore.prepareError'));
      }
    }).finally(() => { if (!abort.signal.aborted) setPending(false); });
    void getLookAheadRecommendations(user, asOf, lang.locale, abort.signal, lang.scriptStyle).then(result => {
      if (!abort.signal.aborted) setLookAheadData(result);
    }).catch((cause: unknown) => {
      if (!abort.signal.aborted && !(cause instanceof DOMException && cause.name === 'AbortError')) {
        setError(cause instanceof Error ? cause.message : t('explore.lookAheadPrepareError'));
      }
    }).finally(() => {
      if (!abort.signal.aborted) setLookAheadPending(false);
    });
    return () => abort.abort();
  }, [user, asOf, lang.locale, retry]);
  async function tryScenario(item: ScenarioRecommendation) {
    if (busy) return;
    setBusy(item.key); setError('');
    try {
      const controller = new AbortController(); execution.current = controller;
      const artifact = await executeScenario(user, item.request, controller.signal);
      if (controller.signal.aborted) return;
      dispatch(openedScenario({ artifact, persona, threadId: null }));
      navigate('/explore?scenario=' + artifact.id);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Unable to open comparison.');
    } finally { setBusy(''); }
  }
  async function submit() {
    if (!question.trim() || voiceBusy || busy) return;
    const text = question.trim();
    if (filter === 'future') {
      navigate('/explore?future=1', { state: { question: text } });
      return;
    }
    const controller = new AbortController(); execution.current = controller;
    setBusy('question'); setError('');
    try {
      const response = await sendConversationTurn(user, {
        text, reference_date: asOf, language: lang.locale, script_style: lang.scriptStyle,
        language_mode: mode, history: [],
      }, controller.signal);
      if (controller.signal.aborted) return;
      const threadId = crypto.randomUUID();
      dispatch(resetConversation(persona));
      dispatch(addMessage({ personaId: persona, message: { id: threadId, sender: 'user', text } }));
      dispatch(addMessage({ personaId: persona, message: { id: response.id, sender: 'preksha', text: response.answer, response } }));
      if (response.simulation) {
        dispatch(openedScenario({ artifact: response.simulation, persona, threadId, response }));
        navigate('/explore?scenario=' + response.simulation.id);
      } else navigate('/ask');
    } catch (cause) {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Unable to interpret this scenario.');
    } finally { if (!controller.signal.aborted) setBusy(''); }
  }
  const lookAheadCards = (filter !== 'past' ? lookAheadData?.items ?? [] : []).map(item => (
    <Box key={'ahead-' + item.key} sx={{ borderRadius: '17px', border: '1px solid', borderColor: c.sandBorder, bgcolor: 'rgba(255,255,255,.94)', p: 2.2, display: 'flex', flexDirection: 'column' }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" gap={1}>
        <Chip size="small" icon={<AutoAwesomeRounded sx={{ fontSize: '11px !important' }} />} label={t('explore.lookAhead')} sx={{ bgcolor: c.softLavender, height: 20, fontSize: 9 }} />
        <Typography sx={{ fontSize: 9, color: 'text.secondary' }}>{t('explore.horizon', { days: item.horizon_days })}</Typography>
      </Stack>
      <Typography sx={{ fontSize: 15, fontWeight: 600, letterSpacing: '-.25px', mt: 1.2 }}>{item.title}</Typography>
      <Typography sx={{ fontSize: 11, lineHeight: 1.6, color: 'text.secondary', mt: .8, mb: 1.2 }}>{item.rationale}</Typography>
      <Stack direction="row" alignItems="center" justifyContent="flex-end" gap={1} sx={{ mt: 'auto', borderTop: '1px solid', borderColor: c.sandBorder, pt: 1 }}>
        <Button size="small" variant="contained" onClick={() => navigate(
          '/explore?future=1&recommendation=' + encodeURIComponent(item.key),
          { state: { lookAheadRecommendation: item } },
        )} sx={{ borderRadius: 9, fontSize: 9.5, whiteSpace: 'nowrap' }}>
          {t('explore.setupScenario')}
        </Button>
      </Stack>
    </Box>
  ));
  const lookBackCards = (filter !== 'future' ? data?.items ?? [] : []).map(item => (
    <Box key={'back-' + item.key} sx={{ borderRadius: '17px', border: '1px solid', borderColor: c.sandBorder, bgcolor: 'rgba(255,255,255,.94)', p: 2.2, display: 'flex', flexDirection: 'column' }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" gap={1}>
        <Chip size="small" icon={<HistoryRounded sx={{ fontSize: '11px !important' }} />} label={t('explore.past')} sx={{ bgcolor: c.softLavender, height: 20, fontSize: 9 }} />
        <Typography sx={{ fontSize: 9, color: 'text.secondary' }}>{item.request.start_date.slice(0, 7)} – {item.request.end_date.slice(0, 7)}</Typography>
      </Stack>
      <Typography sx={{ fontSize: 15, fontWeight: 600, letterSpacing: '-.25px', mt: 1.2 }}>{item.title}</Typography>
      <Typography sx={{ fontSize: 11, lineHeight: 1.6, color: 'text.secondary', mt: .8, mb: 1.2 }}>{item.rationale}</Typography>
      <Typography sx={{ fontSize: 10, color: 'text.secondary', mb: 1.5 }}>{t('explore.recordedSpending')} {money(item.observed_net_paise)} · {item.purchase_count} {t('explore.purchases')}</Typography>
      <Stack direction="row" alignItems="center" justifyContent="space-between" gap={1} sx={{ mt: 'auto', borderTop: '1px solid', borderColor: c.sandBorder, pt: 1 }}>
        <Typography sx={{ fontSize: 10 }}>{item.request.percentage}% {t('explore.reduction')} · {item.request.account_ids.length} {t('explore.accounts')}</Typography>
        <Button size="small" variant="contained" disabled={!!busy} onClick={() => void tryScenario(item)} sx={{ borderRadius: 9, fontSize: 9.5, whiteSpace: 'nowrap' }}>
          {busy === item.key ? t('explore.preparing') : t('explore.tryScenario')}
        </Button>
      </Stack>
    </Box>
  ));
  const scenarioCards = filter === 'all'
    ? Array.from({ length: Math.max(lookAheadCards.length, lookBackCards.length) }, (_, index) => [
        lookAheadCards[index],
        lookBackCards[index],
      ].filter(Boolean)).flat()
    : filter === 'future' ? lookAheadCards : lookBackCards;
  return <Box sx={{ height: '100%', minHeight: 0, overflowY: 'auto', px: { xs: 2, md: 4 }, pb: 3, display: 'flex', flexDirection: 'column' }}>
    <Stack direction="row" justifyContent="space-between" alignItems="center" pt={2} gap={1}>
      <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>{t('explore.activePersona')}: <b>{name}</b> · {accountCount} {t('explore.accountsSynced')}</Typography>
      <Stack direction="row" spacing={1}><Button size="small" onClick={() => navigate('/explore?future=1')} sx={{ borderRadius: 9, bgcolor: 'rgba(255,255,255,.9)', px: 1.5, fontSize: 10 }}>{t('explore.lookAhead')}</Button><Button size="small" startIcon={<TuneRounded sx={{ fontSize: 12 }} />} onClick={() => {
        dispatch(forgetScenario(user)); navigate('/explore?custom=1');
      }} sx={{ borderRadius: 9, bgcolor: 'rgba(255,255,255,.9)', px: 1.5, fontSize: 10 }}>{t('explore.customLookBack')}</Button></Stack>
    </Stack>
    <Box sx={{ flex: 1, width: '100%', maxWidth: 860, mx: 'auto', pt: { xs: 5, md: 9 }, pb: 5 }}>
      <Typography variant="h1" align="center" sx={{ fontSize: { xs: 29, md: 36 }, fontWeight: 700, letterSpacing: '-1.1px' }}>{t('explore.title')}</Typography>
      <Typography align="center" sx={{ fontSize: 12, color: 'text.secondary', maxWidth: 570, mx: 'auto', mt: 1 }}>
        {t('explore.subtitle')}
      </Typography>
      <Box component="form" onSubmit={event => { event.preventDefault(); void submit(); }} sx={{
        maxWidth: 680, mx: 'auto', mt: 3, display: 'flex', alignItems: 'center', bgcolor: 'rgba(255,255,255,.94)',
        border: '1px solid', borderColor: c.lavenderBorder, borderRadius: 9, p: .7, pl: 2, gap: .5,
      }}>
        <InputBase inputProps={{ 'aria-label': 'Describe an Explore scenario', maxLength: 2000 }} value={question} onChange={e => setQuestion(e.target.value)}
          placeholder={t(filter === 'future' ? 'explore.futurePlaceholder' : 'explore.placeholder')} sx={{ flex: 1, fontSize: 11 }} />
        <VoiceInput disabled={!!busy} language={lang.locale} scriptStyle={lang.scriptStyle} onTranscript={setQuestion} onBusy={setVoiceBusy} onError={value => setError(value ?? '')} />
        <IconButton type="submit" aria-label="Ask about this scenario" disabled={!question.trim() || voiceBusy || !!busy} sx={{ width: 30, height: 30, bgcolor: c.inkBlack, color: 'white', '&:hover': { bgcolor: '#333' } }}><ArrowUpwardRounded sx={{ fontSize: 15 }} /></IconButton>
      </Box>
      <Stack direction="row" justifyContent="center" gap={1} mt={2.5} mb={3}>
        {[['all', t('explore.all')], ['past', t('explore.past')], ['future', t('explore.future')]].map(([key, title]) => <Button key={key} size="small" onClick={() => setFilter(key)}
          sx={{ fontSize: 10, borderRadius: 9, bgcolor: filter === key ? c.inkBlack : 'rgba(255,255,255,.9)', color: filter === key ? 'white' : 'text.secondary', px: 1.5, '&:hover': { bgcolor: filter === key ? '#333' : c.softLavender } }}>{title}</Button>)}
      </Stack>
      {error && <Alert severity="warning" sx={{ mb: 2, fontSize: 12 }} action={<Button size="small" onClick={() => setRetry(v => v + 1)}>{t('explore.retry')}</Button>}>{error}</Alert>}
      {((filter === 'future' && lookAheadPending) ||
        (filter === 'past' && pending) ||
        (filter === 'all' && (pending || lookAheadPending)))
        ? <ExploreRecommendationSkeletons />
        : <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 2 }}>
          {scenarioCards}
        </Box>}
      {!pending && !lookAheadPending && scenarioCards.length === 0 && <Box sx={{ p: 4, bgcolor: 'rgba(255,255,255,.8)', borderRadius: 4, textAlign: 'center' }}>
        <AutoAwesomeRounded sx={{ color: c.dustyMauve }} />
        <Typography variant="h4" mt={1}>{t('explore.noScenario')}</Typography>
        <Typography variant="body2" color="text.secondary" mt={1}>{t('explore.noScenarioDescription')}</Typography>
      </Box>}
    </Box>
    <Typography align="center" sx={{ fontSize: 9, color: 'text.secondary' }}>{t('explore.footnote')}</Typography>
  </Box>;
}
