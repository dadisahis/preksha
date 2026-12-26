import { useEffect, useRef, useState } from 'react';
import {
  Alert, Box, Button, Card, CardContent, Chip, CircularProgress, InputBase,
  Stack, Typography,
} from '@mui/material';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';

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
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const activeRequest = useRef<AbortController | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const lastMessage = messages[messages.length - 1];
  const latestResponse = lastMessage?.sender === 'preksha' ? lastMessage.response : undefined;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages.length, pending, personaId]);

  useEffect(() => {
    setError(null);
    setPending(false);
    return () => {
      activeRequest.current?.abort();
      activeRequest.current = null;
    };
  }, [personaId]);

  const startNew = () => {
    activeRequest.current?.abort();
    activeRequest.current = null;
    setPending(false);
    setError(null);
    dispatch(resetConversation(personaId));
  };

  const handleSend = async () => {
    const text = draft.trim();
    if (!text || !data || pending) return;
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
  return <Box sx={{
    display: 'grid', gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1fr) minmax(0, 1.05fr)' },
    gap: 3, alignItems: 'start',
  }}>
    <Card sx={{
      display: 'flex',
      flexDirection: 'column',
      height: { xs: '72vh', lg: 'calc(100vh - 180px)' },
      minHeight: 520,
      maxHeight: 740,
      overflow: 'hidden',
    }}>
      <CardContent sx={{
        p: { xs: 2.5, md: 3.5 },
        flex: 1,
        minHeight: 0,
        display: 'flex',
        flexDirection: 'column',
      }}>
        <Stack spacing={2.5} sx={{ flex: 1, minHeight: 0 }}>
          <Stack direction="row" justifyContent="space-between" alignItems="center">
            <Box>
              <Typography variant="h2">Ask Preksha</Typography>
              <Typography variant="caption">{data.user.display_name} · Recorded transactions</Typography>
            </Box>
            <Button variant="contained" startIcon={<AddRoundedIcon />} onClick={startNew}>New</Button>
          </Stack>
          <Stack
            spacing={2}
            aria-live="polite"
            sx={{
              flex: 1,
              minHeight: 0,
              overflowY: 'auto',
              pr: 1,
              '&::-webkit-scrollbar': { width: 6 },
              '&::-webkit-scrollbar-thumb': {
                backgroundColor: prekshaColors.sandBorder,
                borderRadius: 9999,
              },
              '&::-webkit-scrollbar-thumb:hover': {
                backgroundColor: prekshaColors.mutedGrey,
              },
            }}
          >
            {messages.length === 0 && <Box sx={{ py: 4 }}>
              <Typography variant="h3" mb={2}>What would you like to know?</Typography>
              <Stack spacing={1} alignItems="flex-start">
                {['How much did I spend on groceries last month?', 'How much did I spend on food delivery last month?'].map((question) =>
                  <Button key={question} variant="outlined" onClick={() => dispatch(setDraft(question))}>{question}</Button>)}
              </Stack>
            </Box>}
            {messages.map((message) => <Box key={message.id} sx={{
              alignSelf: message.sender === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '92%', px: 2.5, py: 2, borderRadius: 4,
              bgcolor: message.sender === 'user' ? prekshaColors.inkBlack : prekshaColors.warmIvory,
              color: message.sender === 'user' ? 'white' : 'text.primary',
            }}>
              <Typography variant="caption" color="inherit">{message.sender === 'user' ? 'You' : 'Preksha'}</Typography>
              <Typography variant="body2" color="inherit" mt={0.5}>{message.text}</Typography>
              {message.response?.status === 'clarification' && <Chip size="small" label="Clarification" sx={{ mt: 1 }} />}
            </Box>)}
            {pending && <Stack direction="row" spacing={1} alignItems="center"><CircularProgress size={18} /><Typography variant="body2">Checking recorded spending…</Typography></Stack>}
            <div ref={messagesEndRef} />
          </Stack>
          {error && <Alert severity="error">{error}</Alert>}
          <Box component="form" onSubmit={(event) => { event.preventDefault(); void handleSend(); }}
            sx={{ display: 'flex', gap: 1, p: 1, pl: 2, borderRadius: 4, bgcolor: prekshaColors.warmIvory }}>
            <InputBase fullWidth value={draft} onChange={(event) => dispatch(setDraft(event.target.value))}
              placeholder="Ask about your spending…" inputProps={{ 'aria-label': 'Question', maxLength: 2000 }} disabled={pending} />
            <Button type="submit" variant="contained" startIcon={<AutoAwesomeOutlinedIcon />}
              disabled={pending || !draft.trim()}>Send</Button>
          </Box>
        </Stack>
      </CardContent>
    </Card>
    <SpendingResultPanel response={latestResponse} pending={pending} />
  </Box>;
}
