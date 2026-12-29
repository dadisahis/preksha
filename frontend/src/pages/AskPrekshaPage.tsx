import { useLocation, useNavigate } from 'react-router-dom';
import { openedScenario } from '@/store/exploreSlice';
import { LookBackAnswer } from '@/components/LookBackAnswer';
import { WelcomeTitle } from '@/components/WelcomeTitle';
import { ConversationAssetCards } from '@/components/ConversationAssetCards';
import CloseRoundedIcon from '@mui/icons-material/CloseRounded';
import { SidePanelResizeHandle } from '@/components/SidePanelResizeHandle';
import { SpokenReply } from '@/components/SpokenReply';
import OpenInFullRoundedIcon from '@mui/icons-material/OpenInFullRounded';
import CloseFullscreenRoundedIcon from '@mui/icons-material/CloseFullscreenRounded';
import { BrandMark } from '@/components/PrekshaMark';
import { VoiceInput } from '@/components/VoiceInput';
import { useEffect, useRef, useState } from 'react';
import {
  Alert, Box, Button, Chip, InputBase, IconButton, Tooltip,
  Stack, Typography,
} from '@mui/material';
import { AnswerHeading, FollowUpPills } from '@/components/AnswerDetails';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import ArrowUpwardRoundedIcon from '@mui/icons-material/ArrowUpwardRounded';
import WidgetsOutlinedIcon from '@mui/icons-material/WidgetsOutlined';

import { sendConversationTurn } from '@/api/conversation';
import { FinancialDataStatus } from '@/components/FinancialDataPanels';
import { SpendingResultPanel } from '@/components/SpendingResultPanel';
import { ChatResponseLoader } from '@/components/LoadingStates';
import { useFinancialData } from '@/context/FinancialData';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useAppDispatch, useAppSelector } from '@/store';
import { addMessage, resetConversation, setDraft } from '@/store/conversationSlice';
import { prekshaColors } from '@/theme';

function FinancialText({ text }: { text: string }) {
  const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR',
    minimumFractionDigits: 0, maximumFractionDigits: 2 });
  return text.split(/((?:\u20b9|INR)\s*-?\d(?:[\d,]*\d)?(?:\.\d{1,2})?|\d+(?:\.\d+)?%)/g).map((part, i) => {
    if (i % 2 === 0) return part;
    const value = Number(part.replace(/\u20b9|INR|,|\s/g, ''));
    return <strong key={i}>{Number.isFinite(value) ? money.format(value) : part}</strong>;
  });
}

export function AskPrekshaPage() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const location = useLocation();
  const personaId = useAppSelector((state) => state.app.personaId);
  const language = useAppSelector((state) => state.app.language);
  const languageMode = useAppSelector((state) => state.app.languageMode ?? 'auto');
  const messages = useAppSelector((state) => state.conversation.messagesByPersona[personaId]);
  const draft = useAppSelector((state) => state.conversation.draft);
  const { data, loading, error: dataError } = useFinancialData();
  const [assetsOpen, setAssetsOpen] = useState(false);
  const [assetsWidth, setAssetsWidth] = useState(320);
  const [assetsExpanded, setAssetsExpanded] = useState(false);
  const pageRef = useRef<HTMLDivElement | null>(null);
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [voiceGeneration, setVoiceGeneration] = useState(0);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const activeRequest = useRef<AbortController | null>(null);
  const autoSubmitKey = useRef<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const activeThreadId = useAppSelector(state => state.conversation.activeThreadIdByPersona[personaId]);
  const requestThread = useRef<string | null>(null);
  const assets = messages.filter(message => {
    const response = message.response;
    if (response?.execution) return (response.components?.length ?? 0) > 0;
    return response?.presentation && (response.report || response.monthly || response.spending);
  });
  const isWelcome = messages.length === 0;
  useEffect(() => {
    if (activeRequest.current && requestThread.current === activeThreadId) return;
    activeRequest.current?.abort();
    activeRequest.current = null;
    setPending(false);
    setAssetsOpen(false);
    setVoiceBusy(false);
    setVoiceGeneration(value => value + 1);
    setError(null);
  }, [activeThreadId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages.length, pending, personaId]);

  useEffect(() => {
    setError(null);
    setAssetsOpen(false);
    setVoiceBusy(false);
    setPending(false);
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, [personaId]);

  const startNew = () => {
    setAssetsOpen(false);
    setVoiceGeneration(value => value + 1);
    setVoiceBusy(false);
    activeRequest.current?.abort();
    activeRequest.current = null;
    setPending(false);
    setError(null);
    dispatch(resetConversation(personaId));
  };

  const handleSend = async (followUp?: { key?: string; question: string; index: number }) => {
    if (followUp?.key === 'explore_runway') {
      const draft = followUp.index >= 0
        ? messages[followUp.index]?.response?.look_ahead_draft ?? null
        : null;
      navigate('/explore?future=1', {
        state: {
          question: followUp.question,
          lookAheadDraft: draft,
        },
      });
      return;
    }
    const text = (followUp?.question ?? draft).trim();
    const context = followUp ? messages.slice(0, followUp.index + 1) : messages;
    if (!text || !data || pending || voiceBusy || activeRequest.current) return;
    const controller = new AbortController();
    activeRequest.current = controller;
    setPending(true);
    setError(null);
    const selectedLanguage = LANGUAGE_OPTIONS.find((option) => option.code === language)!;
    const fallbackLanguage = LANGUAGE_OPTIONS.find((option) =>
      option.locale === data.user.preferred_languages[0] && option.scriptStyle === 'native') ?? selectedLanguage;
    const previous = [...context].reverse().find(message => message.response)?.response;
    const requestedLanguage = languageMode === 'selected' ? selectedLanguage : {
      locale: previous?.language ?? fallbackLanguage.locale,
      scriptStyle: previous?.script_style ?? fallbackLanguage.scriptStyle,
    };
    const userId = data.user.id;
    const messageId = crypto.randomUUID();
    requestThread.current = activeThreadId ?? messageId;
    dispatch(addMessage({ personaId, message: { id: messageId, sender: 'user', text } }));
    if (!followUp) dispatch(setDraft(''));
    try {
      const response = await sendConversationTurn(userId, {
        text, reference_date: data.overview.as_of, follow_up_key: followUp?.key,
        previous_result_id: [...context].reverse().find(m => m.response?.execution)?.response?.id,
        previous_scope: [...context].reverse().find(m => m.response?.scope)?.response?.scope,
        language: requestedLanguage.locale, language_mode: languageMode,
        script_style: requestedLanguage.scriptStyle,
        history: context.slice(-10).map((message) => ({
          role: message.sender === 'user' ? 'user' : 'assistant',
          content: message.text.slice(0, 4000),
        })),
      }, controller.signal);
      if (!controller.signal.aborted) dispatch(addMessage({
        personaId, message: { id: response.id, sender: 'preksha', text: response.answer, response },
      }));
    } catch (cause) {
      if (!controller.signal.aborted) {
        setError(cause instanceof Error ? cause.message : 'Unable to answer. Please try again.');
        if (!followUp) dispatch(setDraft(text));
      }
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
        setPending(false);
      }
    }
  };

  useEffect(() => {
    const routeState = location.state as { autoSubmit?: boolean } | null;
    if (!routeState?.autoSubmit || !draft.trim() || !data || pending || voiceBusy) return;
    const key = `${location.key}:${draft}`;
    if (autoSubmitKey.current === key) return;
    autoSubmitKey.current = key;
    navigate(location.pathname, { replace: true, state: null });
    void handleSend();
  }, [location.key, location.pathname, location.state, draft, data, pending, voiceBusy, personaId]);

  if (loading || dataError || !data) return <FinancialDataStatus />;
  const composer = <Box sx={{ width: '100%', flexShrink: 0, pt: 1, pb: 1.5 }}>
    {error && <Alert severity="error" sx={{ mb: 1 }}>{error}</Alert>}
          <Box component="form" onSubmit={(event) => { event.preventDefault(); void handleSend(); }}
            sx={{ display: 'flex', alignItems: 'center', gap: 1, p: 1, pl: 2, borderRadius: 999, bgcolor: 'background.paper', border: '1px solid', borderColor: prekshaColors.lavenderBorder }}>
            <InputBase fullWidth value={draft} onChange={(event) => dispatch(setDraft(event.target.value))}
              placeholder="Ask about your spending…" inputProps={{ 'aria-label': 'Question', maxLength: 2000 }} disabled={pending || voiceBusy} />
          <VoiceInput key={personaId + '-' + voiceGeneration} disabled={pending}
            language={languageMode === 'auto' ? 'unknown' : LANGUAGE_OPTIONS.find(option => option.code === language)!.locale}
            scriptStyle={languageMode === 'selected' ? LANGUAGE_OPTIONS.find(option => option.code === language)!.scriptStyle : 'native'}
            onBusy={setVoiceBusy} onError={setError} onTranscript={text => {
              const combined = [draft.trim(), text].filter(Boolean).join(' ');
              if (combined.length > 2000) setError('Your question is too long. Please shorten it before sending.');
              else dispatch(setDraft(combined));
            }} />
            <Tooltip title="Send question"><span>
              <IconButton type="submit" aria-label="Send question"
                sx={{ width: 34, height: 34, p: 0, bgcolor: 'primary.main', color: 'primary.contrastText',
                  '&:hover': { bgcolor: 'primary.dark' }, '&.Mui-disabled': { bgcolor: 'primary.main', color: 'primary.contrastText', opacity: 0.4 } }}
                disabled={pending || voiceBusy || !draft.trim()}>
                <ArrowUpwardRoundedIcon sx={{ fontSize: 19 }} />
              </IconButton>
            </span></Tooltip>
          </Box>
          <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5, lineHeight: 1.35, fontSize: '0.65rem' }}>
            Audio is sent to Sarvam for transcription. Record up to 25 seconds, review the text, then send.
          </Typography>
  </Box>;
  return <Box ref={pageRef} sx={{ display: 'flex', position: 'relative', height: '100%', flex: 1, minHeight: 0, minWidth: 0 }}>
    <Box sx={{ display: 'flex', flexDirection: 'column', minWidth: 0, minHeight: 0, flex: 1 }}>
    {!isWelcome && <Stack component="header" direction="row" alignItems="center" justifyContent="space-between"
      sx={{ flexShrink: 0, minWidth: 0, px: { xs: 2, md: 3 }, minHeight: 54, borderBottom: '1px solid', borderColor: 'divider', gap: 1, py: 0.5 }}>
      <Stack direction="row" alignItems="center" spacing={1} sx={{ minWidth: 0 }}>
        {!isWelcome && <>
          <BrandMark />
          <Typography component="h1" variant="body2" noWrap fontWeight={700} title={messages[0]?.text}>
            {messages[0]?.text}
          </Typography>
        </>}
      </Stack>
      <Stack direction="row" spacing={1} alignItems="center" sx={{ flexShrink: 0, whiteSpace: 'nowrap' }}>
          {assets.length > 0 && <Tooltip title={assetsOpen ? 'Close assets' : 'Open assets'}>
            <IconButton aria-label={assetsOpen ? 'Close assets' : 'Open assets'} size="small" aria-expanded={assetsOpen}
              aria-controls="conversation-assets" onClick={() => setAssetsOpen(open => !open)}
              sx={{ width: 30, height: 30, bgcolor: 'white', border: '1px solid', borderColor: 'divider' }}>
              <WidgetsOutlinedIcon sx={{ fontSize: 16 }} />
            </IconButton>
          </Tooltip>}
          <Tooltip title="New conversation"><IconButton aria-label="New conversation" size="small"
            onClick={startNew} sx={{ width:30, height:30, bgcolor:'background.paper', border:'1px solid', borderColor:'divider' }}>
            <AddRoundedIcon sx={{fontSize:18}} />
          </IconButton></Tooltip>
        </Stack>
    </Stack>}
    <Box sx={{ width: 'calc(100% - 32px)', maxWidth: 740, mx: 'auto', minHeight: 0, flex: 1,
      containerType: 'inline-size', display: 'flex', flexDirection: 'column',
      justifyContent: isWelcome ? 'center' : 'flex-end' }}>
      {isWelcome ? <Stack spacing={.75} alignItems="center" textAlign="center" sx={{ mb: 1 }}>
        <BrandMark />
        <WelcomeTitle />
        <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 590, fontSize: 13, lineHeight: 1.65 }}>
          Understand where your money goes, compare spending over time, and replay past decisions. Ask by text or voice in English or any of our ten supported Indian languages.
        </Typography>
      </Stack> : <Box sx={{ flex: 1, minHeight: 0, overflowY: 'auto', mr: -2,
        scrollbarWidth: 'thin', scrollbarColor: prekshaColors.lavenderBorder + ' transparent' }}>
        {/* Keep scrollbar space outside the shared message and input column. */}
        <Stack aria-live="polite" sx={{ width: '100cqi', minHeight: '100%', pt: 2, pb: 0.5,
          '& > :first-of-type': { mt: 'auto' }, '& > * + :not(:last-child)': { mt: 2 } }}>
        {messages.map((message, index) => <Box id={'message-' + message.id} key={message.id} sx={{
          alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start',
          width: message.sender === 'preksha' ? '100%' : 'auto',
          minWidth: 0, flexShrink: 0, maxWidth: '100%',
        }}>
        <Box sx={{ px: message.response?.look_back ? 0 : 2, py: 1.5, borderRadius: 3,
          bgcolor: message.response?.look_back ? 'transparent' : message.sender === 'user' ? prekshaColors.inkBlack : 'rgba(255,255,255,0.85)',
          color: message.sender === 'user' ? 'white' : 'text.primary',
          border: message.sender === 'preksha' && !message.response?.look_back ? '1px solid' : 'none', borderColor: 'divider',
        }}>
          {message.response?.look_back ? <LookBackAnswer response={message.response} accounts={data.accounts}
            speechAction={<SpokenReply user={data.user.id} text={message.text} language={message.response.language} />}
            disabled={pending || voiceBusy}
            onQuestion={question => void handleSend({ question, index })}
            onOpen={() => {
              const artifact = message.response!.simulation;
              if (!artifact) return;
              dispatch(openedScenario({ artifact, persona: personaId, threadId: activeThreadId, response: message.response }));
              navigate('/explore?scenario=' + encodeURIComponent(artifact.id));
            }} /> : <>          {message.sender === 'preksha' && <AnswerHeading response={message.response}
              action={message.response && <SpokenReply user={data.user.id} text={message.text} language={message.response.language} />} />}
          <Typography variant="body2" sx={{ lineHeight: 1.6, whiteSpace: 'pre-wrap', overflowWrap: 'anywhere',
            '& strong': { fontWeight: 600 } }}>
            {message.response?.execution ? <FinancialText text={message.text} /> : message.text}
          </Typography>
          {assets.some(asset => asset.id === message.id) && <>
            <Box component="section" aria-label="Financial result" sx={{ mt: 1.5, pt: 1.5, borderTop: '1px solid', borderColor: 'divider', minWidth:0 }}>
              <SpendingResultPanel response={message.response} />
            </Box>
            <Button size="small" startIcon={<WidgetsOutlinedIcon />} sx={{ mt:1, fontSize: '.76rem', color: 'text.secondary' }} onClick={() => {
              setAssetsOpen(true);
              requestAnimationFrame(() => document.getElementById('asset-' + message.id)
                ?.scrollIntoView({behavior:'smooth',block:'nearest'}));
            }}>View in assets</Button>
            {message.response?.simulation && <Button size="small" variant="outlined" sx={{ ml: 1, mt: 1 }}
              onClick={() => {
                const artifact = message.response!.simulation!;
                dispatch(openedScenario({ artifact, persona: personaId, threadId: activeThreadId }));
                navigate('/explore?scenario=' + encodeURIComponent(artifact.id));
              }}>Open Simulation</Button>}
          </>}</>}

        </Box>
        {!!message.response?.follow_ups?.length && <FollowUpPills
          items={message.response.follow_ups} disabled={pending || voiceBusy}
          onSend={item => void handleSend({ key: item.key, question: item.question, index })} />}
        </Box>)}
        {pending && <ChatResponseLoader language={languageMode === 'auto' ? 'EN' : language} />}
        <div ref={messagesEndRef} />
        </Stack>
      </Box>}
      {composer}
      {isWelcome && <Stack direction="row" useFlexGap flexWrap="wrap" justifyContent="center" gap={.75} mt={.75}>
        {['Show my spending by category', 'How much did I spend on food delivery?', 'What is an EMI?'].map(question =>
          <Button key={question} variant="outlined" size="small" sx={{ borderRadius: 20, bgcolor:'rgba(255,255,255,0.7)' }}
            onClick={() => dispatch(setDraft(question))}>{question}</Button>)}
      </Stack>}
    </Box>
    </Box>
    {assets.length > 0 && assetsOpen && <Box id="conversation-assets" component="aside" aria-label="Conversation assets" sx={{
      position: { xs: 'absolute', md: 'relative' }, right: 0, top: 0, bottom: 0, zIndex: 4,
      width: { xs: '100%', md: assetsExpanded ? 'min(70%, 760px)' : assetsWidth },
      maxWidth: '100%', flexShrink: 0, minWidth: 0, minHeight: 0, height: '100%',
      bgcolor: 'white', borderLeft: 0,
      display: 'flex', flexDirection: 'column',
    }}>
      <SidePanelResizeHandle label="Resize assets panel" width={assetsWidth}
        onResize={width => { setAssetsExpanded(false); setAssetsWidth(width); }} />
      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ px: 1.5, minHeight: 54, borderBottom: '1px solid', borderColor: 'divider', flexShrink: 0 }}>
        <Stack direction="row" spacing={.7} alignItems="center">
          <WidgetsOutlinedIcon sx={{ fontSize: 15, color: prekshaColors.dustyMauve }} />
          <Typography sx={{ fontSize: 12, fontWeight: 600 }}>Assets</Typography>
          <Chip size="small" label={assets.reduce((total, asset) => total + (asset.response?.components?.length || 1), 0)}
            sx={{ height: 19, minWidth: 19, fontSize: 10, bgcolor: prekshaColors.softLavender, '& .MuiChip-label': { px: .7 } }} />
        </Stack>
        <Stack direction="row" spacing={.25}>
          <Tooltip title={assetsExpanded ? 'Restore panel width' : 'Expand assets'}><IconButton size="small"
            aria-label={assetsExpanded ? 'Restore assets width' : 'Expand assets'} onClick={() => setAssetsExpanded(value => !value)}
            sx={{ display: { xs: 'none', md: 'inline-flex' } }}>
            {assetsExpanded ? <CloseFullscreenRoundedIcon sx={{ fontSize: 15 }} /> : <OpenInFullRoundedIcon sx={{ fontSize: 15 }} />}
          </IconButton></Tooltip>
          <Tooltip title="Close assets"><IconButton size="small" aria-label="Close assets panel" onClick={() => setAssetsOpen(false)}>
            <CloseRoundedIcon sx={{ fontSize: 17 }} />
          </IconButton></Tooltip>
        </Stack>
      </Stack>
      <Box sx={{ flex: 1, minHeight: 0, overflowY: 'auto', px: 1.5, py: 1.5, scrollbarWidth: 'thin' }}>
        <Typography sx={{ fontSize: 10, color: 'text.secondary', lineHeight: 1.6, mb: 1.5 }}>
          Charts and widgets Preksha created in this conversation. Select one to return to its answer.
        </Typography>
        <ConversationAssetCards assets={assets} onSelect={id => {
          if (window.matchMedia('(max-width: 899px)').matches) setAssetsOpen(false);
          requestAnimationFrame(() => document.getElementById('message-' + id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }));
        }} />
      </Box>
    </Box>}
  </Box>;
}
