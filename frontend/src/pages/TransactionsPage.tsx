import { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  Alert, Box, Button, Card, CircularProgress, Dialog, DialogActions,
  DialogContent, DialogTitle, IconButton, InputBase,
  Pagination, Stack, Typography,
} from '@mui/material';
import AccountBalanceWalletOutlinedIcon from '@mui/icons-material/AccountBalanceWalletOutlined';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import AutoAwesomeRoundedIcon from '@mui/icons-material/AutoAwesomeRounded';
import FileUploadOutlinedIcon from '@mui/icons-material/FileUploadOutlined';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import RemoveRoundedIcon from '@mui/icons-material/RemoveRounded';
import CompareArrowsRoundedIcon from '@mui/icons-material/CompareArrowsRounded';
import LocalOfferOutlinedIcon from '@mui/icons-material/LocalOfferOutlined';
import CategoryOutlinedIcon from '@mui/icons-material/CategoryOutlined';
import { useFinancialData } from '@/context/FinancialData';
import { useAppSelector } from '@/store';
import {
  createTransactionTag, getManagedTransactions, getTransactionTags, updateTransaction,
  type ManagedTransaction, type TransactionTag,
} from '@/api/transactions';
import { formatINR } from '@/utils/format';
import { prekshaColors as c } from '@/theme';
import { WorkspaceLoader } from '@/components/LoadingStates';
import { FinancialDataStatus } from '@/components/FinancialDataPanels';
import { TransactionTable } from '@/components/TransactionTable';
import {
  transactionCategoryOptions as categoryOptions,
  transactionCategoryOptionsForKind,
  transactionLabel as label, TransactionDateField, TransactionFormField, TransactionGlyph, TransactionPill,
  TransactionSelector, TransactionTagPill,
} from '@/components/TransactionControls';

const kinds = ['income', 'expense', 'transfer'] as const;
const PAGE_SIZE = 10;
const dateText = (value: string) => new Date(value + 'T12:00:00').toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
const monthText = (value: string) => new Date(value + 'T12:00:00').toLocaleDateString('en-IN', { month: 'short', year: 'numeric' });

export function TransactionsPage() {
  const { data, loading, error } = useFinancialData();
  const language = useAppSelector(state => state.app.language);
  const [searchParams] = useSearchParams();
  const linkedStart = searchParams.get('start_date');
  const linkedEnd = searchParams.get('end_date');
  const [tags, setTags] = useState<TransactionTag[]>([]);
  const [items, setItems] = useState<ManagedTransaction[]>([]);
  const [totals, setTotals] = useState({ total: 0, income_count: 0, expense_count: 0, transfer_count: 0 });
  const [search, setSearch] = useState('');
  const [kind, setKind] = useState('');
  const [category, setCategory] = useState('');
  const [account, setAccount] = useState('');
  const [tag, setTag] = useState('');
  const [start, setStart] = useState('');
  const [end, setEnd] = useState('');
  const [page, setPage] = useState(1);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState('');
  const [editing, setEditing] = useState<ManagedTransaction | null>(null);
  const [editCategory, setEditCategory] = useState('');
  const [editTags, setEditTags] = useState<string[]>([]);
  const [tagName, setTagName] = useState('');
  const [tagDescription, setTagDescription] = useState('');
  const [tagDialog, setTagDialog] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!data) return;
    setStart(linkedStart && /^\d{4}-\d{2}-\d{2}$/.test(linkedStart) ? linkedStart : `${data.overview.as_of.slice(0, 7)}-01`);
    setEnd(linkedEnd && /^\d{4}-\d{2}-\d{2}$/.test(linkedEnd) ? linkedEnd : data.overview.as_of);
    setPage(1);
  }, [data?.user.id, data?.overview.as_of, linkedStart, linkedEnd]);

  useEffect(() => {
    if (!data) return;
    const controller = new AbortController();
    void getTransactionTags(data.user.id, controller.signal).then(setTags).catch(cause => {
      if (!controller.signal.aborted) setProblem(cause instanceof Error ? cause.message : 'Unable to load tags.');
    });
    return () => controller.abort();
  }, [data?.user.id]);

  useEffect(() => {
    if (!data) return;
    const controller = new AbortController();
    const timer = window.setTimeout(() => {
      setBusy(true); setProblem('');
      const query = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String((page - 1) * PAGE_SIZE) });
      if (search.trim()) query.set('search', search.trim());
      if (kind) query.set('kind', kind);
      if (category) query.set('category', category);
      if (account) query.set('account_id', account);
      if (tag) query.set('tag_id', tag);
      if (start) query.set('start_date', start);
      if (end) query.set('end_date', end);
      void getManagedTransactions(data.user.id, query, controller.signal).then(result => {
        if (controller.signal.aborted) return;
        setItems(result.items); setTotals(result); setBusy(false);
      }).catch(cause => {
        if (controller.signal.aborted) return;
        setProblem(cause instanceof Error ? cause.message : 'Unable to load transactions.'); setBusy(false);
      });
    }, 180);
    return () => { window.clearTimeout(timer); controller.abort(); };
  }, [data?.user.id, search, kind, category, account, tag, start, end, page, searchParams.get('refresh')]);

  const visibleAccounts = useMemo(() => data?.accounts.filter(item => ['bank', 'cash', 'credit_card'].includes(item.kind)) ?? [], [data?.accounts]);
  if (loading) return <WorkspaceLoader title="Loading transactions" subtitle="Opening your account activity..." />;
  if (error || !data) return <FinancialDataStatus />;

  async function saveEdit() {
    if (!data || !editing) return;
    setSaving(true);
    try {
      const updated = await updateTransaction(data.user.id, editing.id, { category: editCategory || null, tag_ids: editTags });
      setItems(current => current.map(item => item.id === updated.id ? updated : item));
      setEditing(null); setProblem('');
    } catch (cause) { setProblem(cause instanceof Error ? cause.message : 'Unable to save the transaction.'); }
    finally { setSaving(false); }
  }
  async function createTag() {
    if (!data || !tagName.trim()) return;
    setSaving(true);
    try {
      const created = await createTransactionTag(data.user.id, tagName.trim(), tagDescription.trim() || null);
      setTags(current => current.some(item => item.id === created.id) ? current : [...current, created].sort((a, b) => a.name.localeCompare(b.name)));
      setEditTags(current => [...current, created.id]); setTagName(''); setTagDescription(''); setTagDialog(false); setProblem('');
    } catch (cause) { setProblem(cause instanceof Error ? cause.message : 'Unable to create the tag.'); }
    finally { setSaving(false); }
  }
  function openEdit(item: ManagedTransaction) {
    setEditing(item); setEditCategory(item.category ?? ''); setEditTags(item.tags.map(value => value.id));
  }

  return <Box sx={{ width: '100%', maxWidth: 1240, mx: 'auto', px: { xs: 1.5, md: 2.5 }, py: { xs: 2, md: 2.5 } }}>
    <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" alignItems={{ md: 'center' }} gap={1.5} mb={1.7}>
      <Box><Typography sx={{ fontSize: 10, color: c.dustyMauve, fontWeight: 600 }}>▣ {visibleAccounts.length} linked accounts · {totals.total} transactions in view</Typography>
        <Typography variant="h2" sx={{ fontSize: { xs: 25, md: 30 }, mt: .25 }}>Transaction Management</Typography>
        <Typography color="text.secondary" sx={{ mt: .25, fontSize: 12 }}>Search, filter, and edit tags across all connected accounts.</Typography></Box>
      <Stack direction="row" gap={1} flexWrap="wrap">
        <Button component={Link} to="/ask" variant="outlined" size="small" startIcon={<AutoAwesomeRoundedIcon sx={{ color: c.dustyMauve, fontSize: 15 }} />} sx={{ border: 0, fontSize: 11, px: 1.4 }}>Ask Preksha</Button>
        <Button component={Link} to={`/transactions/upload?language=${encodeURIComponent(language + '-IN')}`} variant="contained" size="small" startIcon={<FileUploadOutlinedIcon sx={{ fontSize: 15 }} />} sx={{ fontSize: 11, px: 1.5 }}>Upload &amp; Review Statement</Button>
      </Stack>
    </Stack>

    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: 'repeat(2, minmax(0, 1fr))', md: `repeat(${Math.min(Math.max(visibleAccounts.length + 1, 2), 5)}, minmax(0, 1fr))` }, gap: .9, mb: 1.3 }}>
      <AccountCard title="All accounts" subtitle={`${visibleAccounts.length} linked · bank/cash balance`} amount={data.overview.available_balance_paise} iconKind="all" balanceDate={data.overview.as_of} active={!account} onClick={() => { setAccount(''); setPage(1); }} />
      {visibleAccounts.slice(0, 4).map(item => <AccountCard key={item.id} title={item.name} subtitle={`${item.institution_name ?? label(item.kind)}${item.account_suffix ? ` ··${item.account_suffix}` : ''}`}
        amount={item.latest_balance?.balance_paise ?? null} iconKind={item.kind === 'bank' ? item.name.toLowerCase().includes('current') ? 'bank_current' : 'bank_savings' : item.kind} balanceDate={item.latest_balance?.as_of} active={account === item.id} onClick={() => { setAccount(item.id); setPage(1); }} />)}
    </Box>

    {problem && <Alert severity="warning" onClose={() => setProblem('')} sx={{ mb: 1.5 }}>{problem}</Alert>}
    <Card sx={{ px: { xs: 1.2, md: 1.6 }, py: 1.15, borderRadius: 3, bgcolor: 'rgba(255,255,255,.94)', mb: 1.2 }}>
      <Stack direction={{ xs: 'column', md: 'row' }} gap={1} alignItems={{ md: 'center' }} justifyContent="space-between">
        <Stack direction="row" alignItems="center" gap={.8} sx={{ width: { xs: '100%', md: '48%' }, minWidth: 0, px: 1.2, py: .45, border: `1px solid ${c.sandBorder}`, borderRadius: 999, bgcolor: '#F4F2EB' }}>
          <SearchRoundedIcon sx={{ fontSize: 15, color: c.mutedGrey }} />
          <InputBase value={search} onChange={event => { setSearch(event.target.value); setPage(1); }} placeholder="Search merchant, tag, or note…" inputProps={{ 'aria-label': 'Search transactions' }} sx={{ flex: 1, fontSize: 11 }} />
        </Stack>
        <Stack direction="row" gap={.55} useFlexGap flexWrap="wrap" alignItems="center">
          <TransactionPill selected={!kind} onClick={() => { setKind(''); setPage(1); }} icon={<CheckRoundedIcon />}>All</TransactionPill>
          {kinds.map(value => <TransactionPill key={value} tone="sand" selected={kind === value} onClick={() => { setKind(kind === value ? '' : value); setPage(1); }} icon={value === 'income' ? <AddRoundedIcon /> : value === 'expense' ? <RemoveRoundedIcon /> : <CompareArrowsRoundedIcon />}>{label(value)}</TransactionPill>)}
        </Stack>
      </Stack>
      <Stack direction="row" alignItems="center" gap={.55} flexWrap="wrap" sx={{ pt: .9, mt: .9, borderTop: `1px solid ${c.sandBorder}` }}>
        <Typography sx={{ fontSize: 10.5, color: c.dustyMauve, mr: .15 }}>◇ Tags:</Typography>
        <TransactionSelector label="All tags" value={tag} options={tags.map(value => [value.id, `#${value.name}`])} icon={<LocalOfferOutlinedIcon />} minWidth={90} onChange={value => { setTag(value); setPage(1); }} />
        {tags.slice(0, 6).map(value => <TransactionTagPill key={value.id} name={value.name} selected={tag === value.id} onClick={() => { setTag(tag === value.id ? '' : value.id); setPage(1); }} />)}
        <TransactionSelector label="All categories" value={category} options={categoryOptions} icon={<CategoryOutlinedIcon />} onChange={value => { setCategory(value); setPage(1); }} />
        <TransactionDateField label="From" value={start} onChange={value => { setStart(value); setPage(1); }} />
        <TransactionDateField label="To" value={end} onChange={value => { setEnd(value); setPage(1); }} />
        <Typography variant="caption" sx={{ fontSize: 10.5 }}>{start === `${data.overview.as_of.slice(0, 7)}-01` && end === data.overview.as_of ? `This month · ${monthText(data.overview.as_of)}` : 'Custom period'}</Typography>
        <Typography variant="caption" sx={{ ml: 'auto', fontSize: 10.5, whiteSpace: 'nowrap' }}>{busy ? 'Refreshing…' : `Showing ${items.length} of ${totals.total} entries`}</Typography>
      </Stack>
    </Card>

    <Card sx={{ overflow: 'hidden', borderRadius: 3, bgcolor: 'rgba(255,255,255,.95)' }}>
      {busy && items.length === 0 ? <Box sx={{ py: 6, textAlign: 'center' }}><CircularProgress size={22} /></Box> : items.length === 0 ?
        <Box sx={{ py: 7, textAlign: 'center' }}><AccountBalanceWalletOutlinedIcon sx={{ color: c.dustyMauve, fontSize: 32 }} /><Typography variant="subtitle1" sx={{ mt: 1 }}>No transactions match these filters</Typography><Typography variant="body2" color="text.secondary">Try another search or clear a filter.</Typography></Box> :
        <TransactionTable items={items.slice(0, PAGE_SIZE)} accounts={data.accounts} onEdit={openEdit} />}
      {totals.total > PAGE_SIZE && <Stack alignItems="center" py={1.4}><Pagination count={Math.ceil(totals.total / PAGE_SIZE)} page={page} onChange={(_, value) => setPage(value)} size="small" /></Stack>}
    </Card>

    <Dialog open={Boolean(editing)} onClose={() => !saving && setEditing(null)} fullWidth maxWidth="xs">
      <DialogTitle>Organize transaction</DialogTitle><DialogContent><Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>{editing?.counterparty_name ?? editing?.description}</Typography>
        <Box sx={{ mt: .7 }}><TransactionSelector label="Category" value={editCategory} options={transactionCategoryOptionsForKind(editing?.kind)} onChange={setEditCategory} minWidth={280} /></Box>
        <Typography variant="subtitle2" sx={{ mt: 2, mb: .5 }}>Custom tags</Typography><Stack direction="row" useFlexGap flexWrap="wrap" gap={.55}>{tags.map(value => <TransactionTagPill key={value.id} name={value.name} selected={editTags.includes(value.id)} onClick={() => setEditTags(current => current.includes(value.id) ? current.filter(id => id !== value.id) : [...current, value.id])} />)}</Stack>
        <Button size="small" startIcon={<AddRoundedIcon />} sx={{ mt: 1 }} onClick={() => { setTagName(''); setTagDescription(''); setTagDialog(true); }}>Create custom tag</Button>
        <Typography variant="caption" display="block" sx={{ mt: 1 }}>Recorded date, amount and account stay unchanged.</Typography>
      </DialogContent><DialogActions><Button onClick={() => setEditing(null)} disabled={saving}>Cancel</Button><Button variant="contained" onClick={saveEdit} disabled={saving}>{saving ? 'Saving…' : 'Save changes'}</Button></DialogActions>
    </Dialog>
    <Dialog open={tagDialog} onClose={() => !saving && setTagDialog(false)} fullWidth maxWidth="xs"
      slotProps={{ paper: { sx: { borderRadius: 3, border: `1px solid ${c.sandBorder}` } } }}>
      <DialogTitle sx={{ pb: .5, fontSize: 18 }}>Create a custom tag</DialogTitle>
      <DialogContent sx={{ pt: '12px !important' }}>
        <Box component="form" id="create-transaction-tag" onSubmit={event => { event.preventDefault(); void createTag(); }}
          sx={{ display: 'grid', gap: 1.4 }}>
          <TransactionFormField label="Tag name (required)" value={tagName} onChange={setTagName} maxLength={60} />
          <Box>
            <TransactionFormField label="Description (optional)" value={tagDescription} onChange={setTagDescription}
              multiline maxLength={500} />
            <Typography variant="caption" sx={{ display: 'block', mt: .6, fontSize: 10.5, lineHeight: 1.45 }}>
              Add context about what this tag represents. It can help Preksha answer tag-specific questions when tag-aware search is available.
            </Typography>
          </Box>
        </Box>
      </DialogContent>
      <DialogActions sx={{ px: 2.5, pb: 2 }}>
        <Button onClick={() => setTagDialog(false)} disabled={saving}>Cancel</Button>
        <Button type="submit" form="create-transaction-tag" variant="contained"
          disabled={!tagName.trim() || saving}>{saving ? 'Creating…' : 'Create tag'}</Button>
      </DialogActions>
    </Dialog>
  </Box>;
}

function AccountCard({ title, subtitle, amount, balanceDate, iconKind, active, onClick }: { title: string; subtitle: string; amount: number | null; balanceDate?: string; iconKind: string; active: boolean; onClick: () => void }) {
  return <Card component="button" onClick={onClick} aria-pressed={active} sx={{ textAlign: 'left', minWidth: 0, minHeight: 91, p: 1.25, cursor: 'pointer', fontFamily: '"Commissioner", sans-serif', border: `1px solid ${active ? c.inkBlack : c.sandBorder}`, bgcolor: active ? '#FFF' : 'rgba(255,255,255,.85)', borderRadius: 2.5 }}>
    <Stack direction="row" justifyContent="space-between" alignItems="flex-start" gap={.5}><TransactionGlyph accountKind={iconKind} size={29} /><Typography sx={{ fontFamily: '"Fira Code", monospace', fontSize: 11, fontWeight: 600, whiteSpace: 'nowrap' }}>{amount === null ? '—' : formatINR(amount / 100)}</Typography></Stack>
    <Typography noWrap sx={{ fontSize: 11.5, fontWeight: 650, mt: .9, lineHeight: 1.2 }}>{title}</Typography>
    <Typography noWrap variant="caption" display="block" sx={{ fontSize: 9.5 }}>{subtitle}{balanceDate ? ` · ${dateText(balanceDate)}` : ''}</Typography>
  </Card>;
}
