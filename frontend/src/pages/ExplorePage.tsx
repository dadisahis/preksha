import { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import {
  Alert, Box, Button, Checkbox, Chip, CircularProgress, Collapse, FormControlLabel,
  IconButton, InputBase, MenuItem, Slider, Stack, TextField, Tooltip, Typography,
} from '@mui/material';
import { ExploreLanding } from '@/components/ExploreLanding';
import { LookAheadWorkspace } from '@/components/LookAheadWorkspace';
import { ExplorePageSkeleton, WorkspaceLoader } from '@/components/LoadingStates';
import { SidePanelResizeHandle } from '@/components/SidePanelResizeHandle';
import { SpokenReply } from '@/components/SpokenReply';
import OpenInFullRounded from '@mui/icons-material/OpenInFullRounded';
import CloseFullscreenRounded from '@mui/icons-material/CloseFullscreenRounded';
import ViewSidebarRounded from '@mui/icons-material/ViewSidebarRounded';
import HistoryRounded from '@mui/icons-material/HistoryRounded';
import ArrowUpwardRounded from '@mui/icons-material/ArrowUpwardRounded';
import ChevronRightRounded from '@mui/icons-material/ChevronRightRounded';
import AutoAwesomeRounded from '@mui/icons-material/AutoAwesomeRounded';
import TuneRounded from '@mui/icons-material/TuneRounded';
import { useFinancialData } from '@/context/FinancialData';
import { useAppDispatch, useAppSelector } from '@/store';
import { store } from '@/store';
import {
  openedScenario, initializeWorkspace, editScenario, resetScenario,
  startScenarioRequest, finishScenarioRequest, forgetScenario, receivedPresentation, type Workspace,
} from '@/store/exploreSlice';
import { selectThread } from '@/store/conversationSlice';
import { getSimulation, executeScenario, selectPresentation, type LookBackRequest } from '@/api/lookBack';
import { sendConversationTurn } from '@/api/conversation';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { VoiceInput } from '@/components/VoiceInput';
import { SpendingResultPanel } from '@/components/SpendingResultPanel';
import { AnswerHighlights } from '@/components/AnswerHighlights';
import { spokenAnswer } from '@/utils/answerPresentation';
import { previousScope } from '@/utils/conversationScope';
import { LookBackResults, categoryLabels, shortDate, money } from '@/components/LookBackResults';
import { TransactionFormField } from '@/components/TransactionControls';
import { prekshaColors as c } from '@/theme';
import type { AccountData } from '@/api/financial';

function initial(asOf: string, accounts: AccountData[]): LookBackRequest {
  const date = new Date(asOf + 'T12:00:00Z');
  const first = new Date(Date.UTC(date.getUTCFullYear(), date.getUTCMonth() - 6, 1, 12));
  date.setUTCDate(0);
  return { category: 'food_delivery', percentage: 30, start_date: first.toISOString().slice(0, 10),
    end_date: date.toISOString().slice(0, 10), account_ids: accounts.map(a => a.id),
    replay_account_id: accounts.find(a => a.kind === 'bank' || a.kind === 'cash')?.id ?? null };
}
export function ExplorePage() {
  const { data, loading, error } = useFinancialData();
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  const [params] = useSearchParams();
  const id = params.get('scenario');
  const custom = params.get('custom') === '1';
  const future = params.get('future') === '1';
  const persona = useAppSelector(state => state.app.personaId);
  const workspace = useAppSelector(state => data ? state.explore.scenarios[data.user.id] : undefined);
  const [opening, setOpening] = useState('');
  const [failure, setFailure] = useState('');
  useEffect(() => {
    setFailure('');
    if (!data || (!id && !custom)) { setOpening(''); return; }
    const accounts = data.accounts.filter(a => ['bank', 'cash', 'credit_card'].includes(a.kind) && a.currency_code === 'INR');
    dispatch(initializeWorkspace({ user: data.user.id, persona, draft: initial(data.overview.as_of, accounts) }));
    const existing = store.getState().explore.scenarios[data.user.id];
    const target = id;
    if (!target) { setOpening(''); return; }
    setOpening(data.user.id + target);
    const abort = new AbortController();
    void getSimulation(data.user.id, target, abort.signal).then(artifact => {
      if (abort.signal.aborted) return;
      dispatch(openedScenario({ artifact, persona, threadId: existing?.artifact?.id === artifact.id ? existing.threadId : null }));
      setOpening('');
    }).catch((cause: unknown) => {
      if (!abort.signal.aborted) { setFailure(cause instanceof Error ? cause.message : 'Unable to open scenario.'); setOpening(''); }
    });
    return () => abort.abort();
  }, [data?.user.id, id, custom, persona, dispatch]);
  if (loading) return <ExplorePageSkeleton />;
  if (error || !data) return <Alert severity="error" sx={{ m: 3 }}>{error ?? 'Financial context unavailable.'}</Alert>;
  if (future) {
    const state = location.state as {
      question?: string;
      lookAheadRecommendation?: import('@/api/lookAhead').LookAheadRecommendation;
      lookAheadDraft?: import('@/api/conversation').LookAheadDraft;
    } | null;
    return <LookAheadWorkspace
      key={data.user.id}
      user={data.user.id}
      accounts={data.accounts}
      asOf={data.overview.as_of}
      idea={params.get('idea')}
      recommendation={state?.lookAheadRecommendation ?? null}
      draft={state?.lookAheadDraft ?? null}
      question={state?.question ?? null}
    />;
  }
  if (!id && !custom) return <ExploreLanding key={data.user.id} user={data.user.id} name={data.user.display_name}
    accountCount={data.accounts.filter(a => ['bank','cash','credit_card'].includes(a.kind) && a.currency_code === 'INR').length}
    asOf={data.overview.as_of} />;
  if (failure) return <Stack spacing={2} sx={{ p: 3 }}><Alert severity="warning">{failure}</Alert><Button onClick={() => navigate('/ask')}>Return to Ask Preksha</Button><Button onClick={() => {
    const accounts = data.accounts.filter(a => ['bank', 'cash', 'credit_card'].includes(a.kind) && a.currency_code === 'INR');
    dispatch(forgetScenario(data.user.id));
    dispatch(initializeWorkspace({ user: data.user.id, persona, draft: initial(data.overview.as_of, accounts) }));
    setFailure(''); setOpening('');
    navigate('/explore', { replace: true });
  }}>Start a new comparison</Button></Stack>;
  if (opening || !workspace || workspace.persona !== persona || (id && workspace.artifact?.id !== id))
    return <WorkspaceLoader title="Opening simulation" subtitle="Loading your saved scenario..." />;
  return <ExploreWorkspace key={data.user.id} user={data.user.id} name={data.user.display_name}
    accounts={data.accounts.filter(a => ['bank', 'cash', 'credit_card'].includes(a.kind) && a.currency_code === 'INR')}
    asOf={data.overview.as_of} workspace={workspace} />;
}

function ExploreWorkspace({ user, name, accounts, asOf, workspace }: {
  user: string; name: string; accounts: AccountData[]; asOf: string; workspace: Workspace;
}) {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const language = useAppSelector(state => state.app.language);
  const mode = useAppSelector(state => state.app.languageMode);
  const [panelOpen, setPanelOpen] = useState(true);
  const [panelWide, setPanelWide] = useState(false);
  const [panelWidth, setPanelWidth] = useState(320);
  const [accountsOpen, setAccountsOpen] = useState(false);
  const [question, setQuestion] = useState('');
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const abort = useRef<AbortController | null>(null);
  const end = useRef<HTMLDivElement | null>(null);
  const artifact = workspace.artifact;
  const result = artifact?.result;
  const draft = workspace.draft;
  const reference = artifact?.reference_date ?? asOf;
  const lang = LANGUAGE_OPTIONS.find(option => option.code === language) ?? LANGUAGE_OPTIONS[0];
  const summary = result
    ? 'Reducing ' + (categoryLabels[result.request.category] ?? result.request.category).toLowerCase() + ' by ' + result.request.percentage
      + '% over ' + shortDate(result.request.start_date) + ' to ' + shortDate(result.request.end_date)
      + ' would have lowered recorded expenses by ' + money(result.reduction_paise) + '. '
      + (result.replay ? 'The selected replay account would have closed with '
        + money(result.replay.ending_balance_difference_paise) + ' more cash. '
        + (result.replay.scenario.gaps.length ? 'There are still funding gaps to review.' : 'No funding gaps were found in this hypothetical timeline.')
        : 'This comparison covers expenses only; no account balance was replayed.')
    : '';

  useEffect(() => () => abort.current?.abort(), []);
  useEffect(() => {
    if (!artifact || artifact.presentation?.source === 'model' || artifact.presentation?.source === 'fallback') return;
    const controller = new AbortController();
    void selectPresentation(user, artifact, controller.signal).then(updated => {
      if (!controller.signal.aborted) dispatch(receivedPresentation(updated));
    }).catch(() => { /* The calculated presentation is always usable. */ });
    return () => controller.abort();
  }, [user, artifact?.id, artifact?.revision, dispatch]);
  useEffect(() => { end.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, [workspace.messages.length]);
  function edit(patch: Partial<LookBackRequest>) {
    abort.current?.abort();
    dispatch(editScenario({ user, patch }));
  }
  async function send(text?: string) {
    const query = (text ?? question).trim();
    if (!query || workspace.pending || voiceBusy || !artifact) return;
    abort.current?.abort();
    const controller = new AbortController(); abort.current = controller;
    dispatch(startScenarioRequest({ user, question: query, id: crypto.randomUUID() }));
    const generation = store.getState().explore.scenarios[user].generation;
    setQuestion(''); setVoiceError(null);
    try {
      const response = await sendConversationTurn(user, {
        text: query, scenario_id: artifact.id, scenario_revision: artifact.revision, reference_date: reference,
        previous_scope: previousScope(workspace.messages),
        language: lang.locale, script_style: lang.scriptStyle, language_mode: mode,
        history: workspace.messages.slice(-8).map(m => ({ role: m.sender === 'user' ? 'user' : 'assistant', content: m.text.slice(0, 4000) })),
      }, controller.signal);
      if (!controller.signal.aborted) dispatch(finishScenarioRequest({ user, generation, artifact: response.simulation, response }));
    } catch (cause) {
      if (!controller.signal.aborted) dispatch(finishScenarioRequest({ user, generation, error: cause instanceof Error ? cause.message : 'Unable to answer.' }));
    }
  }
  async function run() {
    if (workspace.pending) return;
    abort.current?.abort();
    const controller = new AbortController(); abort.current = controller;
    dispatch(startScenarioRequest({ user }));
    const generation = store.getState().explore.scenarios[user].generation;
    try {
      const next = await executeScenario(user, { ...draft, merchant: draft.merchant?.trim() || null }, controller.signal, artifact);
      if (!controller.signal.aborted) dispatch(finishScenarioRequest({ user, generation, artifact: next }));
    } catch (cause) {
      if (!controller.signal.aborted) dispatch(finishScenarioRequest({ user, generation, error: cause instanceof Error ? cause.message : 'Unable to compare.' }));
    }
  }
  const invalid = !draft.account_ids.length || !draft.start_date || !draft.end_date ||
    draft.start_date > draft.end_date || draft.end_date > reference;
  const field = { '& .MuiInputBase-root': { bgcolor: '#F7F5EF', borderRadius: 5, fontSize: 11, height: 33 }, '& .MuiInputLabel-root': { fontSize: 11 }, '& fieldset': { borderColor: '#E5E0D8' } };
  const selectedNames = accounts.filter(a => draft.account_ids.includes(a.id)).map(a => a.name);
  return <Box sx={{ display: 'grid', gridTemplateColumns: { xs: 'minmax(0,1fr)', lg: panelOpen ? (panelWide ? 'minmax(0,1fr) min(70%, 760px)' : 'minmax(0,1fr) ' + panelWidth + 'px') : 'minmax(0,1fr)' }, height: { lg: '100%' }, minHeight: 0, overflow: { lg: 'hidden' } }}>
    <Box sx={{ overflowY: { lg: 'auto' }, p: { xs: 2, md: 2.5 }, minWidth: 0, scrollbarWidth: 'thin' }}>
      <Box sx={{ maxWidth: 1080, mx: 'auto' }}>
        <Stack direction="row" justifyContent="space-between" alignItems="center" gap={1} mb={.6}>
          <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>Explore / Look Back · Active financial persona: {name}</Typography>
          {!panelOpen && <Button size="small" onClick={() => setPanelOpen(true)} startIcon={<AutoAwesomeRounded sx={{ fontSize: 13 }} />}>Ask Preksha</Button>}
        </Stack>
        <Typography variant="h2" sx={{ fontSize: { xs: 22, md: 26 }, fontWeight: 650, letterSpacing: '-.6px' }}>Scenario: Reduce {(categoryLabels[draft.category] ?? draft.category).toLowerCase()} spending</Typography>
        <Typography sx={{ fontSize: 11, color: 'text.secondary', mt: .5, mb: 2 }}>Simulation period: {shortDate(draft.start_date || asOf)} – {shortDate(draft.end_date || asOf)} {artifact ? ' · Revision ' + artifact.revision : ''}</Typography>
        <Box sx={{ bgcolor: 'rgba(255,255,255,.86)', border: '1px solid', borderColor: c.sandBorder, borderRadius: '18px', p: 2, mb: 2 }}>
          <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', md: '1.1fr 1.5fr 1fr 1fr' }, gap: 1.5, alignItems: 'end' }}>
            <TextField select label="Expense category" size="small" value={draft.category} onChange={e => edit({ category: e.target.value as LookBackRequest['category'] })} sx={field}>
              {Object.entries(categoryLabels).map(([key, label]) => <MenuItem key={key} value={key}>{label.toLowerCase()}</MenuItem>)}
            </TextField>
            <Box><Stack direction="row" justifyContent="space-between"><Typography sx={{ fontSize: 10 }}>Percentage reduction</Typography><Typography sx={{ fontSize: 10, color: 'text.secondary' }}>1% – 100%</Typography></Stack>
              <Stack direction="row" alignItems="center" spacing={1.5}><Slider aria-label="Spending reduction percentage" size="small" min={1} max={100} value={draft.percentage} onChange={(_, value) => edit({ percentage: value as number })} />
                <Chip size="small" label={draft.percentage + '%'} sx={{ fontSize: 11, height: 25, bgcolor: '#F0ECE5' }} /></Stack>
            </Box>
            <TextField label="Start date" type="date" size="small" value={draft.start_date} slotProps={{ inputLabel: { shrink: true } }} onChange={e => edit({ start_date: e.target.value })} sx={field} />
            <TextField label="End date" type="date" size="small" value={draft.end_date} slotProps={{ inputLabel: { shrink: true } }} onChange={e => edit({ end_date: e.target.value })} sx={field} />
          </Box>
          <Box sx={{ mt: 1.5, maxWidth: 280 }}><TransactionFormField label="Merchant (optional, exact name)" value={draft.merchant ?? ''} onChange={value => edit({ merchant: value || null })} /></Box>
          <Stack direction="row" spacing={.7} alignItems="center" flexWrap="wrap" useFlexGap mt={1.5}>
            <Typography sx={{ fontSize: 10 }}>Accounts:</Typography>
            {selectedNames.map(name => <Chip key={name} label={name} size="small" sx={{ fontSize: 10, height: 23, bgcolor: '#F4F1E9' }} />)}
            <Button size="small" startIcon={<TuneRounded sx={{ fontSize: 12 }} />} sx={{ fontSize: 10, minWidth: 0, py: .1 }} onClick={() => setAccountsOpen(v => !v)}>Edit accounts</Button>
          </Stack>
          <Collapse in={accountsOpen}><Stack direction="row" useFlexGap flexWrap="wrap" sx={{ '& .MuiFormControlLabel-label': { fontSize: 11 } }}>
            {accounts.map(a => <FormControlLabel key={a.id} label={a.name} control={<Checkbox size="small" checked={draft.account_ids.includes(a.id)} onChange={(_, checked) => edit({
              account_ids: checked ? [...draft.account_ids, a.id] : draft.account_ids.filter(id => id !== a.id),
              replay_account_id: !checked && draft.replay_account_id === a.id ? null : draft.replay_account_id,
            })} />} />)}
          </Stack></Collapse>
          <Stack direction="row" gap={1} alignItems="center" mt={1}>
            <Typography sx={{ fontSize: 10 }}>Replay:</Typography>
            <TextField select size="small" value={draft.replay_account_id ?? ''} onChange={e => edit({ replay_account_id: e.target.value || null })}
              slotProps={{ select: { inputProps: { 'aria-label': 'Daily balance replay account' } } }} sx={{ ...field, minWidth: 190 }}>
              <MenuItem value="">Expense comparison only</MenuItem>
              {accounts.filter(a => draft.account_ids.includes(a.id) && ['bank', 'cash'].includes(a.kind)).map(a => <MenuItem key={a.id} value={a.id}>{a.name}</MenuItem>)}
            </TextField>
            <Box sx={{ flex: 1 }} />
            <Button size="small" onClick={() => { abort.current?.abort(); dispatch(resetScenario({ user, fallback: initial(asOf, accounts) })); }}>Reset</Button>
            <Button variant="contained" size="small" disabled={invalid || workspace.pending} onClick={() => void run()} sx={{ px: 2, fontSize: 11 }}>
              {workspace.pending ? 'Working…' : '▶ Run Simulation'}
            </Button>
          </Stack>
        </Box>
        {workspace.error && <Alert severity="error" sx={{ mb: 2, fontSize: 12 }} action={artifact ? <Button size="small" onClick={async () => {
          try {
            const latest = await getSimulation(user, artifact.id, new AbortController().signal);
            dispatch(openedScenario({ artifact: latest, persona: workspace.persona, threadId: workspace.threadId }));
          } catch {
            dispatch(forgetScenario(user));
            dispatch(initializeWorkspace({ user, persona: workspace.persona, draft: initial(asOf, accounts) }));
            navigate('/explore', { replace: true });
          }
        }}>Refresh</Button> : undefined}>{workspace.error}</Alert>}
        {workspace.dirty && <Alert severity="info" sx={{ mb: 2, fontSize: 12 }}>Assumptions changed. Run Simulation to update the comparison. The assistant still refers to the last executed result.</Alert>}
        {result && !workspace.dirty ? <LookBackResults result={result} accounts={accounts} presentation={artifact?.presentation} /> :
          <Box sx={{ bgcolor: 'rgba(255,255,255,.7)', border: '1px solid', borderColor: c.sandBorder, borderRadius: 4, p: 4, textAlign: 'center' }}>
            <HistoryRounded sx={{ color: c.dustyMauve, fontSize: 32 }} /><Typography variant="h4" mt={1}>{workspace.dirty ? 'Ready to compare your changes' : 'Explore a different past'}</Typography>
            <Typography variant="body2" color="text.secondary" mt={1}>Choose your assumptions and run a comparison to see spending, daily balances and funding gaps.</Typography>
          </Box>}
        {workspace.threadId && <Button size="small" sx={{ mt: 2 }} onClick={() => {
          dispatch(selectThread({ personaId: workspace.persona, threadId: workspace.threadId! })); navigate('/ask');
        }}>Back to originating conversation</Button>}
      </Box>
    </Box>
    {panelOpen && <Box component="aside" aria-label="Scenario Ask Preksha" sx={{ position: 'relative', borderLeft: 0, bgcolor: 'rgba(250,249,245,.94)', display: 'flex', flexDirection: 'column', minHeight: { xs: 480, lg: 0 }, maxHeight: { xs: 650, lg: 'none' }, minWidth: 0 }}>
      <SidePanelResizeHandle label="Resize Ask Preksha panel" width={panelWide ? 440 : panelWidth} breakpoint="lg"
        onResize={width => { setPanelWide(false); setPanelWidth(width); }} />
      <Stack direction="row" alignItems="center" spacing={1} sx={{ p: 1.5, borderBottom: '1px solid', borderColor: c.sandBorder }}>
        <AutoAwesomeRounded sx={{ fontSize: 17, color: c.dustyMauve }} /><Box sx={{ flex: 1 }}><Typography sx={{ fontSize: 12, fontWeight: 600 }}>Ask Preksha</Typography>
          <Typography sx={{ fontSize: 9, color: 'text.secondary' }}>{artifact ? 'Synced · ' + artifact.result.request.percentage + '% · Revision ' + artifact.revision : 'Run your first simulation'}</Typography></Box>
        <Tooltip title={panelWide ? 'Restore assistant width' : 'Expand assistant'}><IconButton size="small" aria-label="Expand scenario assistant" onClick={() => setPanelWide(v => !v)}>{panelWide ? <CloseFullscreenRounded sx={{ fontSize: 14 }} /> : <OpenInFullRounded sx={{ fontSize: 14 }} />}</IconButton></Tooltip>
        <Tooltip title="Collapse assistant"><IconButton size="small" aria-label="Collapse scenario assistant" onClick={() => setPanelOpen(false)}><ViewSidebarRounded sx={{ fontSize: 15 }} /></IconButton></Tooltip>
      </Stack>
      <Box sx={{ flex: 1, overflowY: 'auto', p: 1.5, scrollbarWidth: 'thin' }} aria-live="polite">
        {workspace.messages.length === 0 && <Box sx={{ p: 1.5, bgcolor: '#F4F2EB', borderRadius: 3, border: '1px solid', borderColor: c.sandBorder }}>
          <Stack direction="row" justifyContent="space-between" alignItems="center" mb={.8}>
            <Typography sx={{ fontSize: 10, fontWeight: 600, color: c.dustyMauve }}><AutoAwesomeRounded sx={{ fontSize: 11, mr: .4, verticalAlign: 'middle' }} />Preksha</Typography>
            {artifact && <SpokenReply user={user} text={summary} language="en-IN" />}
          </Stack>
          <Typography sx={{ fontSize: 11.5, lineHeight: 1.65 }}>{artifact ? summary : 'Run a simulation to explore its results here. You can then change assumptions in your own words.'}</Typography>
          {artifact && <Typography sx={{ fontSize: 10, color: 'text.secondary', mt: 1 }}>Ask about the comparison or adjust an assumption below.</Typography>}
        </Box>}
        {workspace.messages.map(message => <Box key={message.id} sx={{ ml: message.sender === 'user' ? 2 : 0, mb: 1.5, p: 1.5, borderRadius: 3, bgcolor: message.sender === 'user' ? c.inkBlack : 'rgba(255,255,255,.95)', color: message.sender === 'user' ? 'white' : 'text.primary', border: '1px solid', borderColor: message.sender === 'user' ? '#DDCEE2' : c.sandBorder }}>
          {message.sender === 'preksha' && <Stack direction="row" alignItems="center" justifyContent="space-between" mb={.7}>
            <Typography sx={{ fontSize: 10, fontWeight: 600, color: c.dustyMauve }}><AutoAwesomeRounded sx={{ fontSize: 11, verticalAlign: 'middle', mr: .4 }} />Preksha</Typography>
            <SpokenReply user={user} text={spokenAnswer(message.text, message.response)} language={message.response?.language ?? lang.locale} />
          </Stack>}
          <Typography sx={{ fontSize: 11.5, lineHeight: 1.65, whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{message.text}</Typography>
          {message.response?.execution && !message.response.look_back && <SpendingResultPanel response={message.response} />}
          {message.sender === 'preksha' && <AnswerHighlights response={message.response} />}
        </Box>)}
        {workspace.pending && <Stack direction="row" spacing={1}><CircularProgress size={12} /><Typography sx={{ fontSize: 11 }}>Checking your question…</Typography></Stack>}
        <div ref={end} />
      </Box>
      <Box sx={{ p: 1.5, borderTop: '1px solid', borderColor: c.sandBorder }}>
        <Typography sx={{ fontSize: 10, color: 'text.secondary', mb: 1 }}>Suggested follow-ups</Typography>
        <Stack spacing={.7} alignItems="flex-start" mb={1.5}>
          {['What if I reduce spending by 40%?', 'Which month benefits the most?', 'Explain the funding gaps.', 'What assumptions are being made?'].map(text =>
            <Button key={text} size="small" startIcon={<AutoAwesomeRounded sx={{ fontSize: "11px !important" }} />} disabled={!artifact || workspace.pending || voiceBusy} onClick={() => void send(text)} sx={{ fontSize: 9.5, bgcolor: '#F1EFE7', border: '1px solid #E5E1D7', borderRadius: 9, py: .25, px: 1.2, textAlign: 'left' }}>{text}</Button>)}
        </Stack>
        {voiceError && <Typography color="error" sx={{ fontSize: 10 }}>{voiceError}</Typography>}
        <Box component="form" onSubmit={event => { event.preventDefault(); void send(); }} sx={{ display: 'flex', alignItems: 'center', p: .6, pl: 1.4, borderRadius: 9, bgcolor: '#F2F0E8', border: '1px solid #DED7DF', gap: .3 }}>
          <InputBase value={question} onChange={e => setQuestion(e.target.value)} disabled={!artifact || workspace.pending} placeholder="Ask in English, हिन्दी, தமிழ்…" inputProps={{ 'aria-label': 'Scenario question', maxLength: 2000 }} sx={{ flex: 1, fontSize: 11 }} />
          <VoiceInput disabled={!artifact || workspace.pending} language={lang.locale} scriptStyle={lang.scriptStyle}
            onTranscript={setQuestion} onBusy={setVoiceBusy} onError={setVoiceError} />
          <IconButton aria-label="Send scenario question" type="submit" disabled={!artifact || !question.trim() || workspace.pending || voiceBusy} sx={{ bgcolor: c.inkBlack, color: 'white', width: 29, height: 29, '&:hover': { bgcolor: '#333' } }}><ArrowUpwardRounded sx={{ fontSize: 15 }} /></IconButton>
        </Box>
        <Typography sx={{ fontSize: 8, color: 'text.secondary', mt: .7 }}>Audio is sent to Sarvam for transcription. Review before sending.</Typography>
      </Box>
    </Box>}
  </Box>;
}
