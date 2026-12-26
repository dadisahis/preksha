import { BrandMark } from '@/components/PrekshaMark';
import { VoiceInput } from '@/components/VoiceInput';
import { useEffect, useRef, useState } from 'react';
import {
  Alert, Box, Button, Chip, CircularProgress, InputBase, IconButton, Tooltip,
  Stack, Typography,
} from '@mui/material';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import SendRoundedIcon from '@mui/icons-material/SendRounded';

import { sendConversationTurn } from '@/api/conversation';
import { FinancialDataStatus } from '@/components/FinancialDataPanels';
import { SpendingResultPanel } from '@/components/SpendingResultPanel';
import { useFinancialData } from '@/context/FinancialData';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useAppDispatch, useAppSelector } from '@/store';
import { addMessage, resetConversation, setDraft } from '@/store/conversationSlice';
import { prekshaColors } from '@/theme';

export function AskPrekshaPage() {
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((state) => state.app.personaId);
  const language = useAppSelector((state) => state.app.language);
  const languageMode = useAppSelector((state) => state.app.languageMode ?? 'auto');
  const messages = useAppSelector((state) => state.conversation.messagesByPersona[personaId]);
  const draft = useAppSelector((state) => state.conversation.draft);
  const { data, loading, error: dataError } = useFinancialData();
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [voiceGeneration, setVoiceGeneration] = useState(0);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const activeRequest = useRef<AbortController | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const activeThreadId = useAppSelector(state => state.conversation.activeThreadIdByPersona[personaId]);
  const requestThread = useRef<string | null>(null);
  const assets = messages.filter(message => {
    const response = message.response;
    return response?.presentation && (response.report || response.monthly || response.spending);
  });
  const isWelcome = messages.length === 0;
  useEffect(() => {
    if (activeRequest.current && requestThread.current === activeThreadId) return;
    activeRequest.current?.abort();
    activeRequest.current = null;
    setPending(false);
    setVoiceBusy(false);
    setVoiceGeneration(value => value + 1);
    setError(null);
  }, [activeThreadId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages.length, pending, personaId]);

  useEffect(() => {
    setError(null);
    setVoiceBusy(false);
    setPending(false);
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, [personaId]);

  const startNew = () => {
    setVoiceGeneration(value => value + 1);
    setVoiceBusy(false);
    activeRequest.current?.abort();
    activeRequest.current = null;
    setPending(false);
    setError(null);
    dispatch(resetConversation(personaId));
  };

  const handleSend = async () => {
    const text = draft.trim();
    if (!text || !data || pending || voiceBusy) return;
    const controller = new AbortController();
    activeRequest.current = controller;
    setPending(true);
    setError(null);
    const selectedLanguage = LANGUAGE_OPTIONS.find((option) => option.code === language)!;
    const fallbackLanguage = LANGUAGE_OPTIONS.find((option) =>
      option.locale === data.user.preferred_languages[0] && option.scriptStyle === 'native') ?? selectedLanguage;
    const requestedLanguage = languageMode === 'selected' ? selectedLanguage : fallbackLanguage;
    const userId = data.user.id;
    const messageId = crypto.randomUUID();
    requestThread.current = activeThreadId ?? messageId;
    dispatch(addMessage({ personaId, message: { id: messageId, sender: 'user', text } }));
    dispatch(setDraft(''));
    try {
      const response = await sendConversationTurn(userId, {
        text, reference_date: data.overview.as_of,
        previous_scope: [...messages].reverse().find(m => m.response?.scope)?.response?.scope,
        language: requestedLanguage.locale, language_mode: languageMode,
        script_style: requestedLanguage.scriptStyle,
        history: messages.slice(-10).map((message) => ({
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
        dispatch(setDraft(text));
      }
    } finally {
      if (activeRequest.current === controller) {
        activeRequest.current = null;
        setPending(false);
      }
    }
  };

  if (loading || dataError || !data) return <FinancialDataStatus />;
  const composer = <Box sx={{ width: '100%', maxWidth: 740, mx: 'auto' }}>
    {error && <Alert severity="error" sx={{ mb: 1 }}>{error}</Alert>}
          <Box component="form" onSubmit={(event) => { event.preventDefault(); void handleSend(); }}
            sx={{ display: 'flex', alignItems: 'center', gap: 1, p: 1, pl: 2, borderRadius: 4, bgcolor: prekshaColors.warmIvory }}>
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
                sx={{ bgcolor: 'primary.main', color: 'primary.contrastText',
                  '&:hover': { bgcolor: 'primary.dark' } }}
                disabled={pending || voiceBusy || !draft.trim()}>
                <SendRoundedIcon />
              </IconButton>
            </span></Tooltip>
          </Box>
          <Typography variant="caption" color="text.secondary">
            Audio is sent to Sarvam for transcription. Record up to 25 seconds, review the text, then send.
          </Typography>
  </Box>;
  return <Box sx={{
    display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr)',
      lg: assets.length ? 'minmax(0, 1fr) 340px' : 'minmax(0, 1fr)' },
    minHeight: { xs: 'calc(100dvh - 110px)', md: 'calc(100dvh - 140px)' },
    gap: { xs: 3, lg: 4 },
  }}>
    <Box sx={{ minWidth: 0, display: 'flex', flexDirection: 'column',
      height: { xs: 'calc(100dvh - 120px)', md: 'calc(100dvh - 145px)' }, minHeight: 480 }}>
      <Stack direction="row" alignItems="center" justifyContent="space-between" mb={3}>
        <Typography variant="body2" noWrap sx={{ maxWidth: '65%' }}>
          {isWelcome ? '' : messages[0]?.text}
        </Typography>
        {isWelcome ? <Typography variant="caption">Balance {data.overview.available_balance_paise === null
          ? 'unavailable' : new Intl.NumberFormat('en-IN', {style:'currency',currency:'INR',maximumFractionDigits:0})
            .format(data.overview.available_balance_paise / 100)}</Typography>
          : <Button size="small" startIcon={<AddRoundedIcon />} onClick={startNew}>New</Button>}
      </Stack>
      <Box sx={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column',
        justifyContent: isWelcome ? 'center' : 'flex-end' }}>
        {isWelcome ? <Stack spacing={2} alignItems="center" textAlign="center" sx={{ mb: 4 }}>
          <BrandMark />
          <Typography variant="h1">Ask Preksha</Typography>
          <Typography variant="body2" color="text.secondary">
            Speak or type in your language to explore your finances.
          </Typography>
        </Stack> : <Stack spacing={2.5} aria-live="polite"
          sx={{ flex: 1, minHeight: 0, overflowY: 'auto', pb: 3, px: { xs: 0, md: 2 } }}>
          {messages.map(message => <Box key={message.id} sx={{
            alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start',
            maxWidth: '92%', px: 2.5, py: 2, borderRadius: 3,
            bgcolor: message.sender === 'user' ? prekshaColors.inkBlack : 'rgba(255,255,255,0.85)',
            color: message.sender === 'user' ? 'white' : 'text.primary',
            border: message.sender === 'preksha' ? '1px solid' : 'none', borderColor: 'divider',
          }}>
            {message.sender === 'preksha' && <Typography variant="caption">Preksha</Typography>}
            <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{message.text}</Typography>
            {assets.some(asset => asset.id === message.id) && <Button size="small" sx={{ mt: 1 }}
              onClick={() => document.getElementById('asset-' + message.id)?.scrollIntoView({behavior:'smooth',block:'nearest'})}>
              View {message.response?.presentation?.type === 'table' ? 'table' : 'chart'}
            </Button>}
          </Box>)}
          {pending && <Stack direction="row" spacing={1} alignItems="center">
            <CircularProgress size={16} /><Typography variant="body2">Working on your question...</Typography>
          </Stack>}
          <div ref={messagesEndRef} />
        </Stack>}
        {composer}
        {isWelcome && <Stack direction="row" useFlexGap flexWrap="wrap" justifyContent="center" gap={1} mt={2}>
          {['Show my spending by category', 'How much did I spend on food delivery?', 'What is an EMI?'].map(question =>
            <Button key={question} variant="outlined" size="small" sx={{ borderRadius: 20, bgcolor:'rgba(255,255,255,0.7)' }}
              onClick={() => dispatch(setDraft(question))}>{question}</Button>)}
        </Stack>}
      </Box>
    </Box>
    {assets.length > 0 && <Box component="aside" aria-label="Conversation assets" sx={{
      minWidth: 0, borderLeft: { lg: '1px solid' }, borderColor: { lg: 'divider' },
      pl: { lg: 2.5 }, maxHeight: { lg: 'calc(100dvh - 145px)' }, overflowY: { lg: 'auto' },
    }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1}>
        <Typography variant="h3">Assets</Typography><Chip size="small" label={assets.length} />
      </Stack>
      <Typography variant="body2" color="text.secondary" mb={2}>Charts and tables from this conversation.</Typography>
      <Stack spacing={2}>{assets.map((asset, index) => <Box id={'asset-' + asset.id} key={asset.id} sx={{ scrollMarginTop: 16 }}>
        <Typography variant="caption" display="block" mb={1}>{
          asset.response?.presentation?.type === 'table' ? 'Table' : 'Chart'} {index + 1}</Typography>
        <SpendingResultPanel response={asset.response} />
      </Box>)}</Stack>
    </Box>}
  </Box>;
}
