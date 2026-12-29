import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Alert, Box, Button, Checkbox, Chip, CircularProgress, Collapse, FormControlLabel,
  IconButton, InputBase, Stack, Tooltip, Typography,
} from '@mui/material';
import { LineChart } from '@mui/x-charts/LineChart';
import HistoryRounded from '@mui/icons-material/HistoryRounded';
import AddRounded from '@mui/icons-material/AddRounded';
import ExpandMoreRounded from '@mui/icons-material/ExpandMoreRounded';
import ExpandLessRounded from '@mui/icons-material/ExpandLessRounded';
import AutoAwesomeRounded from '@mui/icons-material/AutoAwesomeRounded';
import OpenInFullRounded from '@mui/icons-material/OpenInFullRounded';
import CloseFullscreenRounded from '@mui/icons-material/CloseFullscreenRounded';
import ViewSidebarRounded from '@mui/icons-material/ViewSidebarRounded';
import ArrowUpwardRounded from '@mui/icons-material/ArrowUpwardRounded';
import { getData, type AccountData, type ScheduledData } from '@/api/financial';
import {
  runLookAhead,
  type FutureChange,
  type FutureEvent,
  type LookAheadRecommendation,
  type LookAheadResult,
} from '@/api/lookAhead';
import { sendConversationTurn, type ConversationResponse, type LookAheadDraft } from '@/api/conversation';
import { TransactionFormField, TransactionSelector } from '@/components/TransactionControls';
import { SidePanelResizeHandle } from '@/components/SidePanelResizeHandle';
import { SpokenReply } from '@/components/SpokenReply';
import { VoiceInput } from '@/components/VoiceInput';
import { SpendingResultPanel } from '@/components/SpendingResultPanel';
import { AnswerHighlights } from '@/components/AnswerHighlights';
import { spokenAnswer } from '@/utils/answerPresentation';
import { previousScope } from '@/utils/conversationScope';
import { money, shortDate } from '@/components/LookBackResults';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useAppSelector } from '@/store';
import { prekshaColors as c } from '@/theme';

const panel = {
  bgcolor: 'rgba(255,255,255,.88)',
  border: `1px solid ${c.sandBorder}`,
  borderRadius: '18px',
  p: 2,
};

const addDays = (value: string, count: number) => {
  const day = new Date(value + 'T12:00:00Z');
  day.setUTCDate(day.getUTCDate() + count);
  return day.toISOString().slice(0, 10);
};

const toPaise = (value: string) => {
  if (!/^\d+(\.\d{1,2})?$/.test(value.trim())) return null;
  const [rupees, paise = ''] = value.trim().split('.');
  const amount = Number(rupees) * 100 + Number(paise.padEnd(2, '0'));
  return Number.isSafeInteger(amount) ? amount : null;
};

const toRupees = (value: number) => (value / 100).toFixed(2);

function parseAmountMention(value: string | null | undefined): string {
  if (!value) return '';
  const text = value.trim();
  if (!text || text.includes('%')) return '';
  const normalized = text.replace(/,/g, '').replace(/₹/gi, '').trim();
  const suffix = normalized.match(/(\d+(?:\.\d+)?)\s*(crore|cr|lakh|lac|k)?/i);
  if (!suffix) return '';
  const multipliers: Record<string, number> = {
    k: 1000, lakh: 100000, lac: 100000, crore: 10000000, cr: 10000000,
  };
  const amount = Number(suffix[1]) * (multipliers[(suffix[2] ?? '').toLowerCase()] ?? 1);
  return Number.isFinite(amount) ? String(amount) : '';
}
const ideas: Record<string, string> = {
  trip: 'Goa trip',
  break: 'Career break',
  subscription: 'Subscription change',
};

interface SideMessage {
  id: string;
  sender: 'user' | 'preksha';
  text: string;
  response?: ConversationResponse;
}

export function LookAheadWorkspace({ user, accounts, asOf, idea, recommendation, draft, question: initialQuestion }: {
  user: string;
  accounts: AccountData[];
  asOf: string;
  idea: string | null;
  recommendation: LookAheadRecommendation | null;
  draft: LookAheadDraft | null;
  question: string | null;
}) {
  const navigate = useNavigate();
  const language = useAppSelector(state => state.app.language);
  const mode = useAppSelector(state => state.app.languageMode);
  const lang = LANGUAGE_OPTIONS.find(option => option.code === language) ?? LANGUAGE_OPTIONS[0];

  const cashAccounts = useMemo(
    () => accounts.filter(a => (a.kind === 'bank' || a.kind === 'cash') && a.currency_code === 'INR'),
    [accounts],
  );
  const [accountId, setAccountId] = useState(
    recommendation?.account_id && cashAccounts.some(a => a.id === recommendation.account_id)
      ? recommendation.account_id
      : cashAccounts[0]?.id ?? '',
  );
  const account = cashAccounts.find(a => a.id === accountId);

  const [endDate, setEndDate] = useState(addDays(asOf, recommendation?.horizon_days ?? 30));
  const [opening, setOpening] = useState(
    account?.latest_balance && account.latest_balance.as_of <= asOf
      ? toRupees(account.latest_balance.balance_paise)
      : '',
  );

  // Load scheduled flows across ALL accounts so obligations are never hidden
  const [allPlanned, setAllPlanned] = useState<ScheduledData[]>([]);
  const [plannedLoading, setPlannedLoading] = useState(false);
  const [plannedError, setPlannedError] = useState('');
  const [itemsOpen, setItemsOpen] = useState(false);
  const [addOpen, setAddOpen] = useState(false);

  const [expected, setExpected] = useState<FutureEvent[]>([]);
  const [proposed, setProposed] = useState<FutureEvent[]>([]);
  const [changes, setChanges] = useState<FutureChange[]>([]);
  const [confirmed, setConfirmed] = useState(false);

  const [draftType, setDraftType] = useState<'income' | 'expense'>(
    draft?.kind === 'income_delay' ? 'income' : 'expense',
  );
  const [draftLabel, setDraftLabel] = useState(
    draft?.kind === 'income_delay' ? 'Delay expected income'
      : draft?.kind === 'purchase' ? 'New purchase'
        : draft?.kind === 'purchase_postponement' ? 'Postpone planned purchase'
          : draft?.kind === 'subscription_pause' ? 'Pause subscription'
            : draft?.kind === 'spending_reduction' ? 'Reduce discretionary spending'
              : draft?.kind === 'cash_buffer' ? 'Build a cash buffer'
      : recommendation?.kind === 'income_delay' ? 'Delay expected income'
      : recommendation?.kind === 'purchase_postponement' ? 'Postpone planned purchase'
        : recommendation?.kind === 'subscription_pause' ? 'Pause subscription'
          : recommendation?.kind === 'spending_reduction' ? 'Reduce discretionary spending'
            : recommendation?.kind === 'cash_buffer' ? 'Build a cash buffer'
              : idea === 'trip' ? 'Goa trip' : 'Additional planned cost',
  );
  const [draftDate, setDraftDate] = useState(addDays(asOf,
    draft?.delay_days ?? (draft?.kind === 'income_delay' ? 7 : 7)));
  const [draftAmount, setDraftAmount] = useState(parseAmountMention(draft?.amount_mention));

  const [expectedLabel, setExpectedLabel] = useState('');
  const [expectedType, setExpectedType] = useState<'income' | 'expense'>('income');
  const [expectedDate, setExpectedDate] = useState(addDays(asOf, 7));
  const [expectedAmount, setExpectedAmount] = useState('');

  const [changeTarget, setChangeTarget] = useState('');
  const [changeDate, setChangeDate] = useState('');
  const [changeAmount, setChangeAmount] = useState('');

  const [result, setResult] = useState<LookAheadResult | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  // Collapsible / resizable Ask Preksha side panel (matching Look Back)
  const [panelOpen, setPanelOpen] = useState(true);
  const [panelWide, setPanelWide] = useState(false);
  const [panelWidth, setPanelWidth] = useState(320);
  const [chatInput, setChatInput] = useState('');
  const [messages, setMessages] = useState<SideMessage[]>([]);
  const [chatBusy, setChatBusy] = useState(false);
  const [voiceBusy, setVoiceBusy] = useState(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);

  const abort = useRef<AbortController | null>(null);
  const chatAbort = useRef<AbortController | null>(null);
  const endRef = useRef<HTMLDivElement | null>(null);

  const startDate = addDays(asOf, 1);
  const recorded = account?.latest_balance;

  // All-account totals for honest visibility vs. selected simulation account
  const combinedCashBalance = cashAccounts.reduce(
    (sum, item) => sum + (item.latest_balance && item.latest_balance.as_of <= asOf ? item.latest_balance.balance_paise : 0),
    0,
  );
  const allOpenPlanned = useMemo(
    () => allPlanned.filter(item => item.remaining_amount_paise > 0),
    [allPlanned],
  );
  const accountPlannedEvents: FutureEvent[] = useMemo(
    () => allOpenPlanned
      .filter(item => item.account_id === accountId)
      .map(item => ({
        id: item.id,
        date: item.scheduled_date,
        direction: item.direction === 'inflow' ? 'income' : 'expense',
        amount_paise: item.remaining_amount_paise,
        label: item.description,
      })),
    [allOpenPlanned, accountId],
  );
  const otherAccountObligationsPaise = useMemo(
    () => allOpenPlanned
      .filter(item => item.account_id !== accountId && item.direction === 'outflow')
      .reduce((sum, item) => sum + item.remaining_amount_paise, 0),
    [allOpenPlanned, accountId],
  );

  const aggregated = useMemo(() => {
    const income = allOpenPlanned
      .filter(item => item.direction === 'inflow')
      .reduce((s, item) => s + item.remaining_amount_paise, 0)
      + expected.filter(e => e.direction === 'income').reduce((s, e) => s + e.amount_paise, 0);
    const obligations = allOpenPlanned
      .filter(item => item.direction === 'outflow')
      .reduce((s, item) => s + item.remaining_amount_paise, 0)
      + expected.filter(e => e.direction === 'expense').reduce((s, e) => s + e.amount_paise, 0);
    return {
      income,
      obligations,
      net: income - obligations,
      count: allOpenPlanned.length + expected.length,
    };
  }, [allOpenPlanned, expected]);

  const changeable = [...accountPlannedEvents, ...expected];
  const selectedChange = changeable.find(event => event.id === changeTarget);
  const selectedPlan = allPlanned.find(item => item.id === changeTarget);
  const formError = (date: string, amount: string, label: string) =>
    !label.trim() || !date || date < startDate || date > endDate || !toPaise(amount);

  useEffect(() => () => { abort.current?.abort(); chatAbort.current?.abort(); }, []);
  useEffect(() => { endRef.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, [messages.length]);

  useEffect(() => {
    if (endDate < startDate) { setAllPlanned([]); setPlannedLoading(false); return; }
    const controller = new AbortController();
    const query = new URLSearchParams({ start_date: startDate, end_date: endDate, as_of: asOf, limit: '1000' });
    setPlannedError(''); setAllPlanned([]); setPlannedLoading(true);
    void getData<ScheduledData[]>(`/users/${user}/planned-cash-flows?${query}`, controller.signal)
      .then(rows => { if (!controller.signal.aborted) setAllPlanned(rows); })
      .catch(() => { if (!controller.signal.aborted) setPlannedError('Could not load upcoming plans. Try again before comparing.'); })
      .finally(() => { if (!controller.signal.aborted) setPlannedLoading(false); });
    return () => controller.abort();
  }, [user, asOf, startDate, endDate]);

  function invalidate() { setResult(null); setError(''); }

  function selectAccount(value: string) {
    setAccountId(value); setChanges([]); setConfirmed(false); invalidate();
    const next = cashAccounts.find(item => item.id === value)?.latest_balance;
    setOpening(next && next.as_of <= asOf ? toRupees(next.balance_paise) : '');
  }

  function addEvent(kind: 'expected' | 'scenario') {
    const label = kind === 'expected' ? expectedLabel : draftLabel;
    const date = kind === 'expected' ? expectedDate : draftDate;
    const amount = kind === 'expected' ? expectedAmount : draftAmount;
    if (formError(date, amount, label)) {
      setError('Enter a label, a date inside the horizon and an amount above zero.');
      return;
    }
    const event: FutureEvent = {
      id: crypto.randomUUID(),
      label: label.trim(),
      date,
      direction: kind === 'expected' ? expectedType : draftType,
      amount_paise: toPaise(amount)!,
    };
    if (kind === 'expected') {
      setExpected([...expected, event]);
      setExpectedLabel('');
      setExpectedAmount('');
    } else {
      setProposed([...proposed, event]);
      setDraftAmount('');
    }
    invalidate();
  }

  function addChange() {
    if (!selectedChange || (!changeDate && !changeAmount)) {
      setError('Choose an expected event and a new date or amount.');
      return;
    }
    if (changeDate && changeDate < startDate) {
      setError('The changed date cannot precede the opening balance.');
      return;
    }
    const amount = changeAmount ? toPaise(changeAmount) : null;
    if (changeAmount && amount === null) {
      setError('Enter a valid rupee amount.');
      return;
    }
    const change: FutureChange = {
      event_id: selectedChange.id,
      ...(changeDate ? { date: changeDate } : {}),
      ...(amount !== null ? { amount_paise: amount } : {}),
    };
    setChanges([...changes.filter(item => item.event_id !== changeTarget), change]);
    setChangeTarget(''); setChangeDate(''); setChangeAmount(''); invalidate();
  }

  async function run() {
    const balance = toPaise(opening);
    if (balance === null || endDate < startDate || endDate > addDays(asOf, 60)) {
      setError('Confirm the opening balance and choose a horizon of up to 60 days.');
      return;
    }
    abort.current?.abort();
    const controller = new AbortController(); abort.current = controller;
    setBusy(true); setError(''); setResult(null);
    try {
      const response = await runLookAhead(user, {
        account_id: accountId,
        reference_date: asOf,
        end_date: endDate,
        opening_balance_paise: recorded?.as_of === asOf && balance === recorded.balance_paise ? null : balance,
        expected_events: expected,
        scenario_events: proposed,
        changes,
        assumptions_confirmed: confirmed,
      }, controller.signal);
      if (!controller.signal.aborted) setResult(response);
    } catch (cause) {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Unable to compare.');
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  const comparison = result?.comparison;
  const baseline = comparison?.baseline.days ?? [];
  const scenario = comparison?.scenario.days ?? [];
  const lowest = (days: typeof baseline) =>
    days.length ? Math.min(...days.map(day => day.closing_balance_paise)) : 0;

  const summaryText = result && comparison
    ? `Look Ahead (${shortDate(startDate)} – ${shortDate(endDate)}) on ${account?.name ?? 'selected account'}: `
      + `Opening cash ${money(result.opening_balance_paise)} (${result.opening_source}). `
      + `Baseline ends at ${money(baseline.at(-1)?.closing_balance_paise ?? 0)} `
      + `(lowest ${money(lowest(baseline))}); with your decision it ends at `
      + `${money(scenario.at(-1)?.closing_balance_paise ?? 0)} `
      + `(lowest ${money(lowest(scenario))}). `
      + (comparison.scenario.gaps.length
          ? `${comparison.scenario.gaps.length} funding gap(s) appear.`
          : 'No funding gaps appear in this projection.')
    : '';

  async function sendChat(text?: string) {
    const query = (text ?? chatInput).trim();
    if (!query || chatBusy || voiceBusy) return;
    chatAbort.current?.abort();
    const controller = new AbortController(); chatAbort.current = controller;
    setMessages(prev => [...prev, { id: crypto.randomUUID(), sender: 'user', text: query }]);
    setChatInput(''); setVoiceError(null); setChatBusy(true);
    const contextHeader = result && comparison
      ? `[Active Look Ahead simulation context — ${summaryText} Expected income (all accounts): ${money(aggregated.income)}. Expected obligations (all accounts): ${money(aggregated.obligations)}.]\n`
      : `[Active Look Ahead draft — ${shortDate(startDate)} to ${shortDate(endDate)}. Combined INR cash across bank/cash accounts: ${money(combinedCashBalance)}. Expected income: ${money(aggregated.income)}. Expected obligations: ${money(aggregated.obligations)}.]\n`;
    try {
      const response = await sendConversationTurn(user, {
        text: query,
        previous_scope: previousScope(messages),
        reference_date: asOf,
        language: lang.locale,
        script_style: lang.scriptStyle,
        language_mode: mode,
        history: [
          { role: 'assistant', content: contextHeader.trim() },
          ...messages.slice(-6).map(m => ({
            role: (m.sender === 'user' ? 'user' : 'assistant') as 'user' | 'assistant',
            content: m.text.slice(0, 3500),
          })),
        ],
      }, controller.signal);
      if (!controller.signal.aborted) {
        setMessages(prev => [...prev, { id: response.id, sender: 'preksha', text: response.answer, response }]);
      }
    } catch (cause) {
      if (!controller.signal.aborted) {
        setMessages(prev => [...prev, {
          id: crypto.randomUUID(),
          sender: 'preksha',
          text: cause instanceof Error ? cause.message : 'Unable to answer right now.',
        }]);
      }
    } finally {
      if (!controller.signal.aborted) setChatBusy(false);
    }
  }

  return (
    <Box
      sx={{
        display: 'grid',
        gridTemplateColumns: {
          xs: 'minmax(0,1fr)',
          lg: panelOpen
            ? (panelWide ? 'minmax(0,1fr) min(70%, 760px)' : `minmax(0,1fr) ${panelWidth}px`)
            : 'minmax(0,1fr)',
        },
        height: { lg: '100%' },
        minHeight: 0,
        overflow: { lg: 'hidden' },
      }}
    >
      {/* Left Workspace (matches Look Back) */}
      <Box sx={{ overflowY: { lg: 'auto' }, p: { xs: 2, md: 2.5 }, minWidth: 0, scrollbarWidth: 'thin' }}>
        <Box sx={{ maxWidth: 1080, mx: 'auto', display: 'grid', gap: 2 }}>
          <Stack direction="row" justifyContent="space-between" alignItems="center">
            <Button size="small" onClick={() => navigate('/explore')} sx={{ fontSize: 10, px: 0 }}>
              ← Explore scenarios
            </Button>
            {!panelOpen && (
              <Button
                size="small"
                onClick={() => setPanelOpen(true)}
                startIcon={<AutoAwesomeRounded sx={{ fontSize: 13 }} />}
              >
                Ask Preksha
              </Button>
            )}
          </Stack>

          <Box>
            <Typography sx={{ fontSize: 10, color: c.dustyMauve }}>Explore / Look Ahead</Typography>
            <Typography variant="h2" sx={{ mt: 0.4, fontSize: { xs: 22, md: 26 } }}>
              Can this decision fit your cash flow?
            </Typography>
            {idea && ideas[idea] && (
              <Typography sx={{ mt: 0.5, fontSize: 11.5, color: c.dustyMauve }}>
                Starting idea: {ideas[idea]}
              </Typography>
            )}
            {recommendation && (
              <Typography sx={{ mt: 0.5, fontSize: 11.5, color: c.dustyMauve }}>
                Suggested by Preksha: {recommendation.title}
                {recommendation.reduction_percentage ? ` · ${recommendation.reduction_percentage}% reduction` : ''}
              </Typography>
            )}
            {initialQuestion && (
              <Typography sx={{ mt: 0.5, fontSize: 11.5, color: c.dustyMauve }}>
                Your question: {initialQuestion}
              </Typography>
            )}
          </Box>

          {/* Starting Point */}
          <Box sx={panel}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.5} flexWrap="wrap" gap={1}>
              <Stack direction="row" alignItems="center" spacing={1}>
                <HistoryRounded sx={{ fontSize: 18, color: c.dustyMauve }} />
                <Typography sx={{ fontSize: 13.5, fontWeight: 600 }}>Starting point</Typography>
              </Stack>
              <Chip
                size="small"
                label={`Combined bank/cash: ${money(combinedCashBalance)}`}
                sx={{ fontSize: 10.5, bgcolor: c.softLavender, color: c.inkBlack }}
              />
            </Stack>

            <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr 1fr' }, gap: 1.5 }}>
              <Box>
                <Typography sx={{ fontSize: 11, fontWeight: 500, color: c.warmGrey, mb: 0.55 }}>
                  Simulation account
                </Typography>
                <TransactionSelector
                  label="Select an account"
                  value={accountId}
                  options={cashAccounts.map(item => [item.id, item.name])}
                  onChange={selectAccount}
                  variant="field"
                  allowClear={false}
                />
              </Box>
              <TransactionFormField
                label={`Available cash (₹)`}
                value={opening}
                onChange={value => { setOpening(value); invalidate(); }}
                inputMode="decimal"
              />
              <TransactionFormField
                label="Project through"
                type="date"
                value={endDate}
                onChange={value => { setEndDate(value); setChanges([]); invalidate(); }}
              />
            </Box>

            <Typography sx={{ mt: 1, fontSize: 10.5, color: 'text.secondary' }}>
              {recorded
                ? `Auto-filled from latest snapshot as of ${shortDate(recorded.as_of)} (${money(recorded.balance_paise)}). `
                : 'No balance snapshot recorded yet — enter available cash above. '}
              {otherAccountObligationsPaise > 0
                ? `Cross-account note: ${money(otherAccountObligationsPaise)} in obligations also sit on other accounts.`
                : ''}
            </Typography>
          </Box>

          {/* Compact Aggregated Expected Income & Obligations */}
          <Box sx={panel}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={1.5} flexWrap="wrap" gap={1}>
              <Box>
                <Typography sx={{ fontSize: 13.5, fontWeight: 600 }}>
                  Expected income &amp; obligations (all accounts)
                </Typography>
                <Typography sx={{ fontSize: 10.5, color: 'text.secondary' }}>
                  {shortDate(startDate)} – {shortDate(endDate)} · {aggregated.count} scheduled item(s)
                </Typography>
              </Box>
              <Stack direction="row" spacing={1}>
                <Button
                  size="small"
                  onClick={() => setAddOpen(v => !v)}
                  startIcon={<AddRounded sx={{ fontSize: 15 }} />}
                  sx={{ fontSize: 10.5 }}
                >
                  Add item
                </Button>
                <Button
                  size="small"
                  onClick={() => setItemsOpen(v => !v)}
                  endIcon={itemsOpen ? <ExpandLessRounded sx={{ fontSize: 15 }} /> : <ExpandMoreRounded sx={{ fontSize: 15 }} />}
                  sx={{ fontSize: 10.5 }}
                >
                  {itemsOpen ? 'Hide list' : `View list (${aggregated.count})`}
                </Button>
              </Stack>
            </Stack>

            {plannedError && <Alert severity="warning" sx={{ mb: 1.5, fontSize: 11 }}>{plannedError}</Alert>}
            {plannedLoading && (
              <Typography sx={{ fontSize: 11, color: 'text.secondary', mb: 1 }}>
                Loading recorded plans across accounts…
              </Typography>
            )}

            {/* 3 Crisp Aggregated Tiles */}
            <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(3, 1fr)' }, gap: 1.25 }}>
              <Box sx={{ bgcolor: '#F3F7F2', border: '1px solid #D9E5D7', borderRadius: 3, p: 1.5 }}>
                <Typography sx={{ fontSize: 10.5, color: c.sagePositive, fontWeight: 500 }}>
                  Expected income
                </Typography>
                <Typography className="mono" sx={{ fontSize: 18, fontWeight: 600, mt: 0.25, color: c.sagePositive }}>
                  +{money(aggregated.income)}
                </Typography>
              </Box>
              <Box sx={{ bgcolor: '#FCF4F1', border: '1px solid #EBD3CB', borderRadius: 3, p: 1.5 }}>
                <Typography sx={{ fontSize: 10.5, color: c.terracottaDark, fontWeight: 500 }}>
                  Obligations &amp; expenses
                </Typography>
                <Typography className="mono" sx={{ fontSize: 18, fontWeight: 600, mt: 0.25, color: c.terracottaDark }}>
                  −{money(aggregated.obligations)}
                </Typography>
              </Box>
              <Box sx={{ bgcolor: c.lavenderCard, border: `1px solid ${c.lavenderBorder}`, borderRadius: 3, p: 1.5 }}>
                <Typography sx={{ fontSize: 10.5, color: c.inkBlack, fontWeight: 500 }}>
                  Net expected
                </Typography>
                <Typography className="mono" sx={{ fontSize: 18, fontWeight: 600, mt: 0.25 }}>
                  {aggregated.net >= 0 ? '+' : '−'}{money(Math.abs(aggregated.net))}
                </Typography>
              </Box>
            </Box>

            {/* Collapsible Add Item Form */}
            <Collapse in={addOpen}>
              <Box sx={{ mt: 2, pt: 1.75, borderTop: `1px solid ${c.sandBorder}` }}>
                <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', md: '1.5fr 1fr 1fr 1fr auto' }, gap: 1, alignItems: 'end' }}>
                  <TransactionFormField label="Expected item" value={expectedLabel} onChange={setExpectedLabel} />
                  <Box>
                    <Typography sx={{ fontSize: 11, fontWeight: 500, color: c.warmGrey, mb: 0.55 }}>Type</Typography>
                    <TransactionSelector
                      label="Type"
                      value={expectedType}
                      options={[["income", "Income"], ["expense", "Expense"]]}
                      onChange={value => setExpectedType(value as 'income' | 'expense')}
                      variant="field"
                      allowClear={false}
                    />
                  </Box>
                  <TransactionFormField label="Date" type="date" value={expectedDate} onChange={setExpectedDate} />
                  <TransactionFormField label="Amount (₹)" value={expectedAmount} onChange={setExpectedAmount} inputMode="decimal" />
                  <Button size="small" variant="contained" startIcon={<AddRounded />} onClick={() => addEvent('expected')} sx={{ height: 36, fontSize: 11 }}>
                    Add
                  </Button>
                </Box>
              </Box>
            </Collapse>

            {/* Collapsible Individual Items List */}
            <Collapse in={itemsOpen}>
              <Stack spacing={0.5} sx={{ mt: 2, pt: 1.5, borderTop: `1px solid ${c.sandBorder}`, maxHeight: 220, overflowY: 'auto', pr: 0.5 }}>
                {allOpenPlanned.map(item => {
                  const accName = accounts.find(a => a.id === item.account_id)?.name ?? 'Account';
                  return (
                    <Stack key={item.id} direction="row" justifyContent="space-between" alignItems="center" sx={{ py: 0.5, px: 1, borderRadius: 2, bgcolor: item.account_id === accountId ? '#FAF8F5' : 'transparent' }}>
                      <Typography sx={{ fontSize: 11 }}>
                        {shortDate(item.scheduled_date)} · <strong>{item.description}</strong>{' '}
                        <Box component="span" sx={{ color: 'text.secondary', fontSize: 10 }}>({accName})</Box>
                      </Typography>
                      <Typography className="mono" sx={{ fontSize: 11, color: item.direction === 'inflow' ? c.sagePositive : c.inkBlack }}>
                        {item.direction === 'inflow' ? '+' : '−'}{money(item.remaining_amount_paise)}
                      </Typography>
                    </Stack>
                  );
                })}
                {expected.map(item => (
                  <Stack key={item.id} direction="row" justifyContent="space-between" alignItems="center" sx={{ py: 0.5, px: 1 }}>
                    <Typography sx={{ fontSize: 11 }}>
                      {shortDate(item.date)} · <strong>{item.label}</strong> (added)
                    </Typography>
                    <Stack direction="row" spacing={1} alignItems="center">
                      <Typography className="mono" sx={{ fontSize: 11 }}>
                        {item.direction === 'income' ? '+' : '−'}{money(item.amount_paise)}
                      </Typography>
                      <Button size="small" sx={{ fontSize: 10, minWidth: 0, py: 0 }} onClick={() => {
                        setExpected(expected.filter(row => row.id !== item.id));
                        setChanges(changes.filter(row => row.event_id !== item.id));
                        invalidate();
                      }}>Remove</Button>
                    </Stack>
                  </Stack>
                ))}
                {!aggregated.count && (
                  <Typography sx={{ fontSize: 11, color: 'text.secondary' }}>
                    No scheduled items inside this window yet.
                  </Typography>
                )}
              </Stack>
            </Collapse>
          </Box>

          {/* Decision to test */}
          <Box sx={panel}>
            <Typography sx={{ fontSize: 13.5, fontWeight: 600 }}>Decision to test</Typography>
            <Typography sx={{ fontSize: 11, color: 'text.secondary', mt: 0.4, mb: 1.4 }}>
              Add a trip, purchase, or other event — or change an existing scheduled item.
            </Typography>
            {proposed.length > 0 && (
              <Stack direction="row" flexWrap="wrap" gap={0.75} mb={1.25}>
                {proposed.map(item => (
                  <Chip
                    key={item.id}
                    size="small"
                    label={`${shortDate(item.date)} · ${item.label} · ${money(item.amount_paise)}`}
                    onDelete={() => { setProposed(proposed.filter(row => row.id !== item.id)); invalidate(); }}
                    sx={{ bgcolor: c.softLavender }}
                  />
                ))}
              </Stack>
            )}
            {draft?.amount_mention && (
              <Chip
                size="small"
                label={`From chat: ${draft.amount_mention} · confirm before adding`}
                sx={{ mb: 1, bgcolor: c.terracottaTint, color: c.terracottaDark }}
              />
            )}
            {draft?.delay_days && (
              <Chip
                size="small"
                label={`Suggested delay: ${draft.delay_days} days · confirm the date`}
                sx={{ mb: 1, ml: draft?.amount_mention ? 0.75 : 0, bgcolor: c.terracottaTint, color: c.terracottaDark }}
              />
            )}
            <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', md: '1.5fr 1fr 1fr 1fr auto' }, gap: 1, alignItems: 'end' }}>
              <TransactionFormField label="New event" value={draftLabel} onChange={setDraftLabel} />
              <Box>
                <Typography sx={{ fontSize: 11, fontWeight: 500, color: c.warmGrey, mb: 0.55 }}>Type</Typography>
                <TransactionSelector
                  label="Type"
                  value={draftType}
                  options={[["expense", "Expense"], ["income", "Income"]]}
                  onChange={value => setDraftType(value as 'income' | 'expense')}
                  variant="field"
                  allowClear={false}
                />
              </Box>
              <TransactionFormField label="Date" type="date" value={draftDate} onChange={setDraftDate} />
              <TransactionFormField label="Amount (₹)" value={draftAmount} onChange={setDraftAmount} inputMode="decimal" />
              <Button size="small" startIcon={<AddRounded />} onClick={() => addEvent('scenario')} sx={{ height: 36, fontSize: 11 }}>
                Add
              </Button>
            </Box>

            <Box sx={{ borderTop: `1px solid ${c.sandBorder}`, mt: 2, pt: 1.75 }}>
              <Typography sx={{ fontSize: 11, fontWeight: 500, mb: 1 }}>Change an expected event</Typography>
              <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', md: '2fr 1fr 1fr auto' }, gap: 1, alignItems: 'end' }}>
                <Box>
                  <Typography sx={{ fontSize: 11, color: c.warmGrey, mb: 0.55 }}>Expected event</Typography>
                  <TransactionSelector
                    label="Choose an event"
                    value={changeTarget}
                    options={changeable.map(item => [item.id, `${item.label} · ${money(item.amount_paise)}`])}
                    onChange={value => { setChangeTarget(value); setChangeDate(''); setChangeAmount(''); }}
                    variant="field"
                  />
                </Box>
                <TransactionFormField label="New date (optional)" type="date" value={changeDate} onChange={setChangeDate} />
                <TransactionFormField label="New amount (₹, optional)" value={changeAmount} onChange={setChangeAmount} inputMode="decimal" />
                <Button size="small" onClick={addChange} sx={{ height: 36, fontSize: 11 }}>Apply</Button>
              </Box>
              {selectedPlan?.direction === 'outflow' && !selectedPlan.allows_reduction && (
                <Typography sx={{ mt: 0.7, fontSize: 10, color: c.terracottaDark }}>
                  This recorded obligation cannot be reduced.
                </Typography>
              )}
              {changes.length > 0 && (
                <Stack direction="row" flexWrap="wrap" gap={0.75} mt={1}>
                  {changes.map(change => (
                    <Chip
                      key={change.event_id}
                      size="small"
                      label={`${changeable.find(item => item.id === change.event_id)?.label ?? 'Event'} → ${change.amount_paise === undefined ? 'same amount' : money(change.amount_paise)}${change.date ? ` on ${shortDate(change.date)}` : ''}`}
                      onDelete={() => { setChanges(changes.filter(item => item.event_id !== change.event_id)); invalidate(); }}
                    />
                  ))}
                </Stack>
              )}
            </Box>
          </Box>

          {/* Confirm & Run */}
          <Box sx={{ ...panel, background: 'linear-gradient(115deg, #FAF9F4, #F0E9F2)' }}>
            <FormControlLabel
              control={<Checkbox size="small" checked={confirmed} onChange={(_, value) => { setConfirmed(value); invalidate(); }} />}
              label={<Typography sx={{ fontSize: 11 }}>I reviewed the opening cash, expected totals and scenario amounts.</Typography>}
            />
            <Stack direction="row" alignItems="center" spacing={1.25} mt={1} flexWrap="wrap">
              <Button
                variant="contained"
                disabled={!accountId || !confirmed || !!plannedError || plannedLoading || busy || (!proposed.length && !changes.length)}
                onClick={() => void run()}
                sx={{ fontSize: 11, borderRadius: 9, px: 2.5 }}
              >
                {busy ? 'Comparing…' : '▶ Run Simulation'}
              </Button>
              <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>
                Simulates {account?.name ?? 'selected account'} · No records are changed.
              </Typography>
            </Stack>
          </Box>

          {error && <Alert severity="warning">{error}</Alert>}

          {/* Results */}
          {result && comparison && (
            <Box sx={{ ...panel, display: 'grid', gap: 2 }} aria-live="polite">
              <Box>
                <Typography sx={{ fontSize: 15.5, fontWeight: 600 }}>Cash flow comparison</Typography>
                <Typography sx={{ fontSize: 11, color: 'text.secondary' }}>
                  {shortDate(startDate)} – {shortDate(endDate)} · Opening {money(result.opening_balance_paise)} ({result.opening_source})
                </Typography>
              </Box>
              <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', md: 'repeat(4,1fr)' }, gap: 1 }}>
                {[
                  ['Baseline end', baseline.at(-1)?.closing_balance_paise ?? 0],
                  ['Decision end', scenario.at(-1)?.closing_balance_paise ?? 0],
                  ['Lowest baseline', lowest(baseline)],
                  ['Lowest with decision', lowest(scenario)],
                ].map(([label, value]) => (
                  <Box key={label as string} sx={{ bgcolor: c.lavenderCard, p: 1.5, borderRadius: 2.5, border: `1px solid ${c.lavenderBorder}` }}>
                    <Typography sx={{ fontSize: 10, color: 'text.secondary' }}>{label}</Typography>
                    <Typography className="mono" sx={{ fontSize: 16.5, fontWeight: 600, mt: 0.25 }}>
                      {money(value as number)}
                    </Typography>
                  </Box>
                ))}
              </Box>
              <Box sx={{ width: '100%', height: 280 }}>
                <LineChart
                  xAxis={[{ scaleType: 'point', data: baseline.map(day => shortDate(day.date)) }]}
                  series={[
                    { label: 'Baseline', data: baseline.map(day => day.closing_balance_paise / 100), color: '#6E9A74' },
                    { label: 'With decision', data: scenario.map(day => day.closing_balance_paise / 100), color: '#9B73A0' },
                  ]}
                  height={280}
                />
              </Box>
              {comparison.scenario.gaps.map(gap => (
                <Alert key={gap.start_date} severity="warning" sx={{ fontSize: 11 }}>
                  Cash falls short from {shortDate(gap.start_date)} to {shortDate(gap.last_shortfall_date)}; peak need {money(gap.peak_shortfall_paise)}.
                  {gap.recovery_date ? ` Recovers ${shortDate(gap.recovery_date)}.` : ' No recovery inside this period.'}
                </Alert>
              ))}
              {!comparison.scenario.gaps.length && (
                <Alert severity="success" sx={{ fontSize: 11 }}>
                  No funding gap appears in this listed projection.
                </Alert>
              )}
              <Stack gap={0.35}>
                {result.notes.map(note => (
                  <Typography key={note} sx={{ fontSize: 10, color: 'text.secondary' }}>• {note}</Typography>
                ))}
              </Stack>
            </Box>
          )}
        </Box>
      </Box>

      {/* Right Ask Preksha Side Panel (matching Look Back) */}
      {panelOpen && (
        <Box
          component="aside"
          aria-label="Look Ahead Ask Preksha"
          sx={{
            position: 'relative',
            borderLeft: 0,
            bgcolor: 'rgba(250,249,245,.94)',
            display: 'flex',
            flexDirection: 'column',
            minHeight: { xs: 480, lg: 0 },
            maxHeight: { xs: 650, lg: 'none' },
            minWidth: 0,
          }}
        >
          <SidePanelResizeHandle
            label="Resize Ask Preksha panel"
            width={panelWide ? 440 : panelWidth}
            breakpoint="lg"
            onResize={width => { setPanelWide(false); setPanelWidth(width); }}
          />
          <Stack direction="row" alignItems="center" spacing={1} sx={{ p: 1.5, borderBottom: `1px solid ${c.sandBorder}` }}>
            <AutoAwesomeRounded sx={{ fontSize: 17, color: c.dustyMauve }} />
            <Box sx={{ flex: 1 }}>
              <Typography sx={{ fontSize: 12, fontWeight: 600 }}>Ask Preksha</Typography>
              <Typography sx={{ fontSize: 9, color: 'text.secondary' }}>
                {result ? `Synced · ${account?.name ?? 'Account'}` : 'Ready to explain your projection'}
              </Typography>
            </Box>
            <Tooltip title={panelWide ? 'Restore assistant width' : 'Expand assistant'}>
              <IconButton size="small" aria-label="Expand scenario assistant" onClick={() => setPanelWide(v => !v)}>
                {panelWide ? <CloseFullscreenRounded sx={{ fontSize: 14 }} /> : <OpenInFullRounded sx={{ fontSize: 14 }} />}
              </IconButton>
            </Tooltip>
            <Tooltip title="Collapse assistant">
              <IconButton size="small" aria-label="Collapse scenario assistant" onClick={() => setPanelOpen(false)}>
                <ViewSidebarRounded sx={{ fontSize: 15 }} />
              </IconButton>
            </Tooltip>
          </Stack>

          <Box sx={{ flex: 1, overflowY: 'auto', p: 1.5, scrollbarWidth: 'thin' }} aria-live="polite">
            {messages.length === 0 && (
              <Box sx={{ p: 1.5, bgcolor: '#F4F2EB', borderRadius: 3, border: `1px solid ${c.sandBorder}` }}>
                <Stack direction="row" justifyContent="space-between" alignItems="center" mb={0.8}>
                  <Typography sx={{ fontSize: 10, fontWeight: 600, color: c.dustyMauve }}>
                    <AutoAwesomeRounded sx={{ fontSize: 11, mr: 0.4, verticalAlign: 'middle' }} />
                    Preksha
                  </Typography>
                  {result && <SpokenReply user={user} text={summaryText} language="en-IN" />}
                </Stack>
                <Typography sx={{ fontSize: 11.5, lineHeight: 1.65 }}>
                  {result
                    ? summaryText
                    : 'Run a Look Ahead simulation to review its closing balances and funding gaps here, then ask follow-up questions.'}
                </Typography>
              </Box>
            )}
            {messages.map(message => (
              <Box
                key={message.id}
                sx={{
                  ml: message.sender === 'user' ? 2 : 0,
                  mb: 1.5,
                  p: 1.5,
                  borderRadius: 3,
                  bgcolor: message.sender === 'user' ? c.inkBlack : 'rgba(255,255,255,.95)',
                  color: message.sender === 'user' ? 'white' : 'text.primary',
                  border: `1px solid ${message.sender === 'user' ? '#DDCEE2' : c.sandBorder}`,
                }}
              >
                {message.sender === 'preksha' && (
                  <Stack direction="row" alignItems="center" justifyContent="space-between" mb={0.7}>
                    <Typography sx={{ fontSize: 10, fontWeight: 600, color: c.dustyMauve }}>
                      <AutoAwesomeRounded sx={{ fontSize: 11, verticalAlign: 'middle', mr: 0.4 }} />
                      Preksha
                    </Typography>
                    <SpokenReply user={user} text={spokenAnswer(message.text, message.response)} language={message.response?.language ?? lang.locale} />
                  </Stack>
                )}
                <Typography sx={{ fontSize: 11.5, lineHeight: 1.65, whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
                  {message.text}
                </Typography>
                {message.response?.execution && !message.response.look_back && (
                  <SpendingResultPanel response={message.response} />
                )}
                {message.sender === 'preksha' && <AnswerHighlights response={message.response} />}
              </Box>
            ))}
            {chatBusy && (
              <Stack direction="row" spacing={1} alignItems="center">
                <CircularProgress size={12} />
                <Typography sx={{ fontSize: 11 }}>Checking your question…</Typography>
              </Stack>
            )}
            <div ref={endRef} />
          </Box>

          <Box sx={{ p: 1.5, borderTop: `1px solid ${c.sandBorder}` }}>
            <Typography sx={{ fontSize: 10, color: 'text.secondary', mb: 1 }}>Suggested follow-ups</Typography>
            <Stack spacing={0.7} alignItems="flex-start" mb={1.5}>
              {[
                'How does this decision affect my cash?',
                'Summarize the funding gaps.',
                'What assumptions are being made?',
                'What were my recent monthly expenses?',
              ].map(text => (
                <Button
                  key={text}
                  size="small"
                  startIcon={<AutoAwesomeRounded sx={{ fontSize: '11px !important' }} />}
                  disabled={chatBusy || voiceBusy}
                  onClick={() => void sendChat(text)}
                  sx={{ fontSize: 9.5, bgcolor: '#F1EFE7', border: '1px solid #E5E1D7', borderRadius: 9, py: 0.25, px: 1.2, textAlign: 'left' }}
                >
                  {text}
                </Button>
              ))}
            </Stack>
            {voiceError && <Typography color="error" sx={{ fontSize: 10 }}>{voiceError}</Typography>}
            <Box
              component="form"
              onSubmit={event => { event.preventDefault(); void sendChat(); }}
              sx={{ display: 'flex', alignItems: 'center', p: 0.6, pl: 1.4, borderRadius: 9, bgcolor: '#F2F0E8', border: '1px solid #DED7DF', gap: 0.3 }}
            >
              <InputBase
                value={chatInput}
                onChange={e => setChatInput(e.target.value)}
                disabled={chatBusy}
                placeholder="Ask in English, हिन्दी, தமிழ்…"
                inputProps={{ 'aria-label': 'Look Ahead question', maxLength: 2000 }}
                sx={{ flex: 1, fontSize: 11 }}
              />
              <VoiceInput
                disabled={chatBusy}
                language={lang.locale}
                scriptStyle={lang.scriptStyle}
                onTranscript={setChatInput}
                onBusy={setVoiceBusy}
                onError={setVoiceError}
              />
              <IconButton
                aria-label="Send Look Ahead question"
                type="submit"
                disabled={!chatInput.trim() || chatBusy || voiceBusy}
                sx={{ bgcolor: c.inkBlack, color: 'white', width: 29, height: 29, '&:hover': { bgcolor: '#333' } }}
              >
                <ArrowUpwardRounded sx={{ fontSize: 15 }} />
              </IconButton>
            </Box>
            <Typography sx={{ fontSize: 8, color: 'text.secondary', mt: 0.7 }}>
              Audio is sent to Sarvam for transcription. Review before sending.
            </Typography>
          </Box>
        </Box>
      )}
    </Box>
  );
}
