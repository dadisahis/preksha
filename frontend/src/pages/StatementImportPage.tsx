import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  Alert, Box, Button, Card, Checkbox, Chip, CircularProgress, Dialog, DialogActions,
  DialogContent, DialogTitle, IconButton, Pagination, Stack, Table, TableBody,
  TableCell, TableHead, TableRow, TextField, Tooltip, Typography,
} from '@mui/material';
import ArrowBackRoundedIcon from '@mui/icons-material/ArrowBackRounded';
import AutoAwesomeRoundedIcon from '@mui/icons-material/AutoAwesomeRounded';
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded';
import FileUploadOutlinedIcon from '@mui/icons-material/FileUploadOutlined';
import EditOutlinedIcon from '@mui/icons-material/EditOutlined';
import { useFinancialData } from '@/context/FinancialData';
import {
  approveStatement, createTransactionTag, getStatementImport, getTransactionTags, updateImportRow,
  uploadStatement, type ImportRow, type StatementImport, type TransactionTag,
} from '@/api/transactions';
import { formatINR } from '@/utils/format';
import { prekshaColors as c } from '@/theme';
import { WorkspaceLoader } from '@/components/LoadingStates';
import { FinancialDataStatus } from '@/components/FinancialDataPanels';
import { ErrorScreen } from '@/components/ErrorScreen';
import {
  transactionCategories as categories, transactionCategoryOptionsForKind,
  TransactionAccountPill, TransactionFormField, TransactionGlyph, TransactionPill, TransactionSelector, TransactionTagPill,
} from '@/components/TransactionControls';

const dateText = (value: string) => new Date(value + 'T12:00:00').toLocaleDateString('en-IN', { day: '2-digit', month: 'short' });
const kindLabel = (value: string | null) => (value ?? 'Unknown').replaceAll('_', ' ').replace(/\b\w/g, letter => letter.toUpperCase());
const REVIEW_PAGE_SIZE = 10;

export function StatementImportPage() {
  const { data, loading, error, reload } = useFinancialData();
  const { jobId } = useParams();
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [job, setJob] = useState<StatementImport | null>(null);
  const [tags, setTags] = useState<TransactionTag[]>([]);
  const [accountId, setAccountId] = useState('');
  const [selectedRows, setSelectedRows] = useState<string[]>([]);
  const [page, setPage] = useState(1);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState('');
  const [jobRetry, setJobRetry] = useState(0);
  const [notice, setNotice] = useState('');
  const [editing, setEditing] = useState<ImportRow | null>(null);
  const [editDate, setEditDate] = useState('');
  const [editAmount, setEditAmount] = useState('');
  const [editKind, setEditKind] = useState('expense');
  const [editDescription, setEditDescription] = useState('');
  const [editCategory, setEditCategory] = useState('');
  const [editProblem, setEditProblem] = useState('');
  const [editTags, setEditTags] = useState<string[]>([]);
  const [tagDialog, setTagDialog] = useState(false);
  const [tagName, setTagName] = useState('');
  const pollTimer = useRef<number | null>(null);
  const accounts = data?.accounts.filter(item => ['bank', 'credit_card'].includes(item.kind) && item.currency_code === 'INR') ?? [];

  useEffect(() => {
    setPage(1);
    setJob(null);
    setAccountId('');
    setSelectedRows([]);
  }, [jobId]);

  useEffect(() => {
    if (!data) return;
    const controller = new AbortController();
    void getTransactionTags(data.user.id, controller.signal).then(setTags).catch(() => undefined);
    return () => controller.abort();
  }, [data?.user.id]);

  useEffect(() => {
    if (!data || !jobId) { setJob(null); return; }
    setProblem('');
    let active = true;
    const controller = new AbortController();
    const poll = async () => {
      try {
        const current = await getStatementImport(data.user.id, jobId, controller.signal);
        if (!active) return;
        setJob(current);
        setAccountId(previous => previous || current.account_id || '');
        setSelectedRows(previous => {
          if (previous.length) return previous.filter(id => current.rows.some(row => row.id === id && row.status === 'ready' && !row.duplicate));
          return current.rows.filter(row => row.status === 'ready' && !row.duplicate).map(row => row.id);
        });
        if (current.status === 'submitting' || current.status === 'processing') {
          pollTimer.current = window.setTimeout(() => { void poll(); }, 3000);
        }
      } catch (cause) {
        if (active && !controller.signal.aborted) setProblem(cause instanceof Error ? cause.message : 'Unable to load this import.');
      }
    };
    void poll();
    return () => { active = false; controller.abort(); if (pollTimer.current !== null) window.clearTimeout(pollTimer.current); };
  }, [data?.user.id, jobId, jobRetry]);

  useEffect(() => {
    if (!data || !jobId || !accountId || job?.status !== 'review') return;
    const controller = new AbortController();
    void getStatementImport(data.user.id, jobId, controller.signal, accountId).then(latest => {
      if (controller.signal.aborted) return;
      setJob(current => current?.id === latest.id ? { ...current, rows: latest.rows } : current);
      setSelectedRows(current => current.filter(id => latest.rows.some(row => row.id === id && row.status === 'ready' && !row.duplicate)));
    }).catch(cause => {
      if (!controller.signal.aborted) setProblem(cause instanceof Error ? cause.message : 'Unable to check possible duplicates.');
    });
    return () => controller.abort();
  }, [data?.user.id, jobId, accountId, job?.status]);

  if (loading) return <WorkspaceLoader title="Loading statement" subtitle="Opening your account details..." />;
  if (error || !data) return <FinancialDataStatus />;
  if (jobId && !job) return problem
    ? <ErrorScreen title="We couldn't open this statement"
      description="The review could not be loaded. Try again to check the import job."
      detail={problem} onRetry={() => setJobRetry(value => value + 1)}
      onBack={() => navigate('/transactions')} backLabel="Back to transactions" />
    : <WorkspaceLoader title="Opening statement review" subtitle="Loading extracted transactions..." />;
  if (jobId && job?.id === jobId && job.status === 'failed') return <ErrorScreen title="We couldn't process this statement"
    description="Please check the PDF and upload it again to start a new review."
    detail={job.error_message} onRetry={() => navigate('/transactions/upload')}
    retryLabel="Upload another statement" onBack={() => navigate('/transactions')}
    backLabel="Back to transactions" />;

  async function startUpload() {
    if (!file || !data) return;
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) { setProblem('Choose a PDF bank statement.'); return; }
    setBusy(true); setProblem('');
    const controller = new AbortController();
    try {
      const created = await uploadStatement(data.user.id, file, controller.signal);
      navigate(`/transactions/import/${created.id}`, { replace: true });
    } catch (cause) { setProblem(cause instanceof Error ? cause.message : 'Unable to upload this statement.'); }
    finally { setBusy(false); }
  }
  function openRow(row: ImportRow) {
    setEditing(row); setEditDate(row.occurred_on ?? ''); setEditAmount(row.amount_paise === null ? '' : (row.amount_paise / 100).toFixed(2));
    setEditKind(row.kind ?? 'expense'); setEditDescription(row.description); setEditCategory(row.category ?? ''); setEditTags(row.tags.map(item => item.id));
    setEditProblem('');
  }
  async function saveRow() {
    if (!data || !jobId || !editing) return;
    const amount = Number(editAmount);
    if (!editDate || !Number.isFinite(amount) || amount === 0 || !editDescription.trim()) { setEditProblem('Enter a date, non-zero amount and description to review this row.'); return; }
    setBusy(true); setEditProblem('');
    try {
      await updateImportRow(data.user.id, jobId, editing.id, {
        occurred_on: editDate, amount_paise: Math.round(amount * 100), kind: editKind as ImportRow['kind'],
        description: editDescription.trim(), category: editCategory || null, tag_ids: editTags, reviewed: true,
      });
      const latest = await getStatementImport(data.user.id, jobId, new AbortController().signal, accountId || undefined);
      setJob(latest);
      const reviewed = latest.rows.find(row => row.id === editing.id);
      setSelectedRows(current => reviewed?.status === 'ready' && !reviewed.duplicate && !current.includes(reviewed.id) ? [...current, reviewed.id] : current.filter(id => latest.rows.some(row => row.id === id && row.status === 'ready' && !row.duplicate)));
      setEditing(null);
    } catch (cause) { setEditProblem(cause instanceof Error ? cause.message : 'Unable to save the row.'); }
    finally { setBusy(false); }
  }
  async function approve() {
    if (!data || !jobId || !accountId || selectedRows.length === 0) return;
    setBusy(true); setProblem(''); setNotice('');
    try {
      const result = await approveStatement(data.user.id, jobId, accountId, selectedRows);
      setNotice(`${result.added} transaction${result.added === 1 ? '' : 's'} added to ${accounts.find(item => item.id === accountId)?.name ?? 'the account'}${result.duplicates ? ` · ${result.duplicates} duplicate${result.duplicates === 1 ? '' : 's'} skipped` : ''}.`);
      const latest = await getStatementImport(data.user.id, jobId, new AbortController().signal, accountId);
      setJob(latest); setSelectedRows(latest.rows.filter(row => row.status === 'ready' && !row.duplicate).map(row => row.id));
      reload();
    } catch (cause) { setProblem(cause instanceof Error ? cause.message : 'Unable to add these rows.'); }
    finally { setBusy(false); }
  }
  async function createTag() {
    if (!data) return;
    if (!tagName.trim()) return;
    try {
      const tag = await createTransactionTag(data.user.id, tagName.trim());
      setTags(current => current.some(item => item.id === tag.id) ? current : [...current, tag]);
      setEditTags(current => [...current, tag.id]);
      setTagName(''); setTagDialog(false);
    } catch (cause) { setProblem(cause instanceof Error ? cause.message : 'Unable to create this tag.'); }
  }

  if (!jobId) return <Box sx={{ maxWidth: 960, mx: 'auto', px: { xs: 1.5, md: 3 }, py: { xs: 2, md: 3 } }}>
    <Button component={Link} to="/transactions" startIcon={<ArrowBackRoundedIcon />} sx={{ mb: 1 }}>Back to Transaction Management</Button>
    <Typography variant="h2" sx={{ fontSize: { xs: 25, md: 32 } }}>Upload &amp; Review Bank Statement</Typography>
    <Typography color="text.secondary" sx={{ mt: .5, mb: 2 }}>Upload a statement PDF. Extracted rows stay in review until you choose an account and approve them.</Typography>
    {problem && <Alert severity="warning" sx={{ mb: 1.5 }}>{problem}</Alert>}
    <Card sx={{ p: { xs: 2, md: 3 }, borderRadius: 4, bgcolor: 'rgba(255,255,255,.92)' }}>
      <Stack spacing={2}>
        <Box sx={{ p: { xs: 2, md: 3 }, border: `1px dashed ${c.dustyMauve}`, bgcolor: '#FAF8F6', borderRadius: 3, textAlign: 'center' }}>
          <FileUploadOutlinedIcon sx={{ color: c.dustyMauve, fontSize: 32 }} /><Typography variant="h4" sx={{ mt: .7 }}>Choose your bank statement</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: .4 }}>PDF only · up to 20 MB</Typography>
          <Button component="label" variant="outlined" sx={{ mt: 1.5 }}>Browse PDF<input hidden type="file" accept="application/pdf,.pdf" onChange={event => setFile(event.target.files?.[0] ?? null)} /></Button>
          {file && <Typography variant="body2" sx={{ mt: 1 }}>{file.name} · {(file.size / (1024 * 1024)).toFixed(1)} MB</Typography>}
        </Box>
        <Box sx={{ p: 1.5, bgcolor: c.lavenderCard, borderRadius: 2.5 }}><Stack direction="row" gap={1} alignItems="flex-start"><AutoAwesomeRoundedIcon sx={{ fontSize: 17, mt: .2, color: c.dustyMauve }} /><Typography variant="caption">Sarvam Document AI extracts transaction rows and suggests categories. Preksha holds the PDF temporarily while the queued job starts, then removes its bytes after Sarvam accepts it. The job metadata and review rows stay in Preksha. Check every row before adding it.</Typography></Stack></Box>
        <Stack direction="row" justifyContent="flex-end"><Button variant="contained" onClick={startUpload} disabled={!file || busy} startIcon={busy ? <CircularProgress size={16} color="inherit" /> : <FileUploadOutlinedIcon />}>{busy ? 'Submitting to extraction…' : 'Upload & start extraction'}</Button></Stack>
      </Stack>
    </Card>
  </Box>;

  const matchedAccount = accounts.find(item => item.id === job?.account_id);
  const readyRows = job?.rows.filter(row => row.status === 'ready' && !row.duplicate) ?? [];
  const reviewCount = job?.rows.filter(row => row.status === 'review' || row.status === 'invalid').length ?? 0;
  const isWorking = job?.status === 'submitting' || job?.status === 'processing';
  const allCompleted = job?.status === 'completed';
  const canChooseAccount = !job?.account_id;
  if (!job) return null;
  const pageCount = Math.max(1, Math.ceil(job.rows.length / REVIEW_PAGE_SIZE));
  const currentPage = Math.min(page, pageCount);
  const pageStart = (currentPage - 1) * REVIEW_PAGE_SIZE;
  const visibleRows = job.rows.slice(pageStart, pageStart + REVIEW_PAGE_SIZE);

  return <Box sx={{ width: '100%', maxWidth: 1120, mx: 'auto', px: { xs: 1.5, md: 2.5 }, py: { xs: 1.5, md: 2.5 } }}>
    <Button component={Link} to="/transactions" startIcon={<ArrowBackRoundedIcon />} size="small" sx={{ mb: .5 }}>Back to Transaction Management</Button>
    <Typography variant="h2" sx={{ fontSize: { xs: 24, md: 30 } }}>Upload &amp; Review Bank Statement</Typography>
    <Stack direction="row" useFlexGap flexWrap="wrap" gap={.7} sx={{ my: 1.2 }}>
      <ProgressPill done label="1. Upload" /><ProgressPill done={job.status !== 'submitting' && job.status !== 'processing'} label="2. AI extraction" /><ProgressPill done={allCompleted} active={job.status === 'review'} label="3. Review & edit" /><ProgressPill done={allCompleted} label="4. Add to ledger" />
    </Stack>
    {problem && <Alert severity="error" sx={{ mb: 1 }}>{problem}</Alert>}
    {notice && <Alert severity="success" sx={{ mb: 1 }} action={<Button color="inherit" size="small" onClick={() => navigate('/transactions')}>View transactions</Button>}>{notice}</Alert>}
    {isWorking && <Card sx={{ mb: 1.2, p: 2, borderRadius: 3, bgcolor: 'rgba(255,255,255,.9)' }}><Stack direction="row" alignItems="center" gap={1.4}><CircularProgress size={22} sx={{ color: c.dustyMauve }} /><Box><Typography variant="subtitle2">Extracting statement transactions</Typography><Typography variant="caption">This happens in the background. You can keep this page open while the job finishes.</Typography></Box></Stack></Card>}
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 1.2, mb: 1.2 }}>
      <Card sx={{ p: 1.5, borderRadius: 3, bgcolor: 'rgba(255,255,255,.92)' }}><Stack direction="row" alignItems="center" gap={1.2}><Box sx={{ width: 42, height: 42, borderRadius: 2, bgcolor: c.softLavender, display: 'grid', placeItems: 'center' }}><FileUploadOutlinedIcon /></Box><Box sx={{ minWidth: 0, flex: 1 }}><Typography variant="subtitle2" noWrap>{job.original_filename}</Typography><Typography variant="caption">{job.institution_name ?? 'Bank not identified'}{job.account_suffix ? ` · account ending ${job.account_suffix}` : ''} · {job.rows.length} rows found</Typography></Box>{job.status !== 'completed' && <Button component={Link} to="/transactions/upload" size="small" variant="outlined">Upload another</Button>}</Stack></Card>
      <Card sx={{ p: 1.5, borderRadius: 3, bgcolor: 'rgba(255,255,255,.92)' }}><Stack direction="row" alignItems="center" gap={1.2}><Box sx={{ width: 42, height: 42, borderRadius: 2, bgcolor: '#E3EFDF', display: 'grid', placeItems: 'center' }}><AutoAwesomeRoundedIcon /></Box><Box sx={{ flex: 1 }}><Typography variant="subtitle2">AI extracted &amp; tagged {job.rows.length} entries</Typography><Typography variant="caption">{readyRows.length} ready · {reviewCount} need review · {job.rows.filter(row => row.duplicate).length} possible duplicates</Typography></Box>{reviewCount > 0 && <Chip size="small" label={`${reviewCount} to review`} sx={{ bgcolor: c.terracottaTint, fontSize: 10 }} />}</Stack></Card>
    </Box>
    {!isWorking && job.status === 'review' && <Card sx={{ p: 1.5, mb: 1.2, borderRadius: 3, bgcolor: 'rgba(255,255,255,.9)' }}>
      <Stack direction={{ xs: 'column', md: 'row' }} alignItems={{ md: 'flex-start' }} gap={2}>
        <Box sx={{ flex: 1, minWidth: 0 }}>
          <Typography variant="subtitle2">Add approved rows to an existing account</Typography>
          <Typography variant="caption">{selectedRows.length} selected across all pages</Typography>
          {matchedAccount && <Typography variant="caption" display="block" sx={{ mt: .5 }}>Matched by statement institution and account suffix: {matchedAccount.institution_name ?? matchedAccount.name} ··{matchedAccount.account_suffix}. Confirm the selected account before adding.</Typography>}
          {!job.account_id && <Typography variant="caption" display="block" sx={{ mt: .5 }}>The statement account could not be matched uniquely. Choose the existing account that owns these transactions.</Typography>}
        </Box>
        <Stack spacing={.75} alignItems={{ xs: 'flex-start', md: 'flex-end' }} sx={{ flexShrink: 0 }}>
          {canChooseAccount ? <TransactionSelector label="Select an account" value={accountId} onChange={setAccountId} minWidth={240}
            options={accounts.map(item => [item.id, `${item.institution_name ?? item.name}${item.account_suffix ? ` ··${item.account_suffix}` : ''}`])} />
            : <TransactionAccountPill name={matchedAccount?.institution_name ?? matchedAccount?.name ?? 'Matched account'} suffix={matchedAccount?.account_suffix} kind={matchedAccount?.kind} />}
          <Button variant="contained" size="small" startIcon={busy ? <CircularProgress size={13} color="inherit" /> : <CheckCircleOutlineRoundedIcon />}
            disabled={busy || !accountId || selectedRows.length === 0} onClick={approve}
            sx={{ minHeight: 28, px: 1.35, py: .35, fontSize: 11, whiteSpace: 'nowrap', '& .MuiButton-startIcon': { mr: .5 }, '& .MuiSvgIcon-root': { fontSize: 15 } }}>Approve &amp; add</Button>
        </Stack>
      </Stack>
    </Card>}
    <Card sx={{ borderRadius: 3, overflow: 'hidden', bgcolor: 'rgba(255,255,255,.94)' }}>
      {job.rows.length === 0 && !isWorking ? <Box sx={{ py: 5, textAlign: 'center' }}><Typography>No transaction rows were extracted.</Typography></Box> : <Box sx={{ overflowX: 'auto' }}><Table size="small" sx={{ minWidth: 850 }}><TableHead><TableRow sx={{ bgcolor: '#F4F2EC' }}>{['Status', 'Date', 'Parsed description', 'AI category', 'Tags (editable)', 'Amount', 'Edit', 'Add'].map(title => <TableCell key={title} align={title === 'Amount' ? 'right' : title === 'Edit' || title === 'Add' ? 'center' : 'left'} sx={{ fontSize: 10.5, fontWeight: 650, py: 1 }}>{title}</TableCell>)}</TableRow></TableHead><TableBody>
        {visibleRows.map(row => {
          const canApprove = row.status === 'ready' && !row.duplicate;
          return <TableRow key={row.id} sx={{ bgcolor: row.status === 'review' || row.status === 'invalid' ? '#FFFCFB' : 'white' }}>
            <TableCell><Chip size="small" label={row.duplicate ? 'Possible duplicate' : row.status === 'ready' ? 'Ready' : row.status === 'added' ? 'Added' : row.status === 'invalid' ? 'Needs details' : 'Review'} sx={{ height: 21, fontSize: 9.5, bgcolor: row.duplicate ? c.terracottaTint : row.status === 'ready' || row.status === 'added' ? c.sageTint : '#FFF0E8' }} /></TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap', fontSize: 11 }}>{row.occurred_on ? dateText(row.occurred_on) : '—'}</TableCell>
            <TableCell sx={{ minWidth: 190 }}><Stack direction="row" alignItems="center" gap={.7}><TransactionGlyph category={row.category} kind={row.kind} size={26} /><Box><Typography sx={{ fontSize: 11.5, fontWeight: 550 }}>{row.counterparty_name ?? row.description}</Typography>{row.counterparty_name && <Typography variant="caption">{row.description}</Typography>}{row.source_page && <Typography variant="caption" display="block">Page {row.source_page}{row.confidence !== null ? ` · ${Math.round(row.confidence * 100)}% field confidence` : ''}</Typography>}</Box></Stack></TableCell>
            <TableCell sx={{ minWidth: 130 }}>{row.category ? <TransactionPill>{categories[row.category] ?? row.category}</TransactionPill> : <Typography variant="caption">Choose category</Typography>}</TableCell>
            <TableCell sx={{ minWidth: 150 }}><Stack direction="row" gap={.35} flexWrap="wrap">{row.tags.map(item => <TransactionTagPill key={item.id} name={item.name} />)}{!row.tags.length && <Typography variant="caption">No tags</Typography>}</Stack></TableCell>
            <TableCell align="right" sx={{ fontSize: 11, fontWeight: 600, whiteSpace: 'nowrap', color: row.amount_paise !== null && row.amount_paise > 0 ? c.sagePositive : c.terracottaDark }}>{row.amount_paise === null ? '—' : `${row.amount_paise > 0 ? '+' : '−'}${formatINR(Math.abs(row.amount_paise) / 100)}`}</TableCell>
            <TableCell align="center">{job.status === 'review' && row.status !== 'added' && row.status !== 'duplicate' && <Tooltip title="Edit extracted transaction"><IconButton size="small" aria-label={`Edit ${row.counterparty_name ?? row.description}`} onClick={() => openRow(row)}><EditOutlinedIcon sx={{ fontSize: 17, color: c.warmGrey }} /></IconButton></Tooltip>}</TableCell>
            <TableCell align="center">{job.status === 'review' && canApprove && <Tooltip title="Include this row when adding transactions"><Checkbox size="small" aria-label={`Include ${row.counterparty_name ?? row.description} when adding transactions`} checked={selectedRows.includes(row.id)} onChange={event => setSelectedRows(current => event.target.checked ? [...current, row.id] : current.filter(id => id !== row.id))} sx={{ p: .4 }} /></Tooltip>}</TableCell>
          </TableRow>;
        })}
      </TableBody></Table></Box>}
      {job.rows.length > REVIEW_PAGE_SIZE && <Stack direction={{ xs: 'column', sm: 'row' }} alignItems="center" justifyContent="space-between" gap={1} sx={{ p: 1.2, borderTop: `1px solid ${c.sandBorder}` }}>
        <Typography variant="caption">Showing {pageStart + 1}–{Math.min(pageStart + REVIEW_PAGE_SIZE, job.rows.length)} of {job.rows.length} entries</Typography>
        <Pagination count={pageCount} page={currentPage} onChange={(_, value) => setPage(value)} size="small" />
      </Stack>}
      {job.status === 'review' && <Typography variant="caption" display="block" sx={{ p: 1.2, borderTop: `1px solid ${c.sandBorder}` }}>
        Added rows appear in Transactions. Recorded bank balance snapshots keep their original dates and values; check the account's latest statement balance separately.
      </Typography>}
      {allCompleted && <Stack direction="row" justifyContent="flex-end" sx={{ p: 1.2, borderTop: `1px solid ${c.sandBorder}` }}><Button component={Link} to="/transactions" variant="contained">Return to transactions</Button></Stack>}
    </Card>

    <Dialog open={Boolean(editing)} onClose={() => !busy && setEditing(null)} fullWidth maxWidth="sm"
      PaperProps={{ sx: { borderRadius: 4, border: '1px solid', borderColor: c.lavenderBorder, background: 'linear-gradient(180deg, #F6F0F8 0%, #FFFFFF 44%)' } }}>
      <DialogTitle sx={{ px: 3, pt: 2.5, pb: .5 }}><Stack direction="row" alignItems="center" gap={.9}>
        <EditOutlinedIcon sx={{ fontSize: 18, color: c.dustyMauve }} />Review extracted transaction
      </Stack></DialogTitle>
      <DialogContent sx={{ px: 3, pb: 1 }}>
        <Typography variant="caption" display="block">{editing?.counterparty_name ?? editing?.description}{editing?.source_page ? ` · Page ${editing.source_page}` : ''}</Typography>
        {editProblem && <Alert severity="warning" sx={{ mt: 1.5 }}>{editProblem}</Alert>}
        <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 1.5, mt: 2 }}>
          <TransactionFormField label="Transaction date" type="date" value={editDate} onChange={setEditDate} />
          <Box><TransactionFormField label="Amount (₹)" value={editAmount} onChange={setEditAmount} inputMode="decimal" />
            <Typography variant="caption" display="block" sx={{ mt: .4 }}>Use a minus sign for money out.</Typography></Box>
          <Box sx={{ display: 'grid', gap: .55, alignContent: 'start' }}>
            <Typography sx={{ fontSize: 11, fontWeight: 600, color: c.warmGrey }}>Transaction type</Typography>
            <TransactionSelector label="Transaction type" value={editKind} variant="field" allowClear={false}
              options={['income', 'expense', 'transfer', 'adjustment'].map((value): [string, string] => [value, kindLabel(value)])}
              onChange={value => { setEditKind(value); setEditCategory(''); }} />
          </Box>
          <Box sx={{ display: 'grid', gap: .55, alignContent: 'start' }}>
            <Typography sx={{ fontSize: 11, fontWeight: 600, color: c.warmGrey }}>Category</Typography>
            {editKind === 'income' || editKind === 'expense'
              ? <TransactionSelector label="Choose category" value={editCategory} variant="field"
                  options={transactionCategoryOptionsForKind(editKind)} onChange={setEditCategory} />
              : <Box sx={{ height: 36, px: 1.2, display: 'flex', alignItems: 'center', bgcolor: c.warmIvory,
                  border: `1px solid ${c.sandBorder}`, borderRadius: 2, color: c.warmGrey, fontSize: 12.5 }}>Not applicable</Box>}
          </Box>
          <Box sx={{ gridColumn: '1 / -1' }}><TransactionFormField label="Description" value={editDescription} onChange={setEditDescription} multiline /></Box>
        </Box>
        <Box sx={{ mt: 2, pt: 1.5, borderTop: `1px solid ${c.sandBorder}` }}>
          <Stack direction="row" alignItems="center" justifyContent="space-between" gap={1} mb={1}>
            <Typography sx={{ fontSize: 11, fontWeight: 600, color: c.warmGrey }}>Custom tags</Typography>
            <Button size="small" onClick={() => setTagDialog(true)} sx={{ px: 1, py: .25, fontSize: 11 }}>+ New tag</Button>
          </Stack>
          <Stack direction="row" useFlexGap flexWrap="wrap" gap={.5}>
            {tags.map(item => <TransactionTagPill key={item.id} name={item.name} selected={editTags.includes(item.id)}
              onClick={() => setEditTags(current => current.includes(item.id) ? current.filter(id => id !== item.id) : [...current, item.id])} />)}
            {!tags.length && <Typography variant="caption">No custom tags yet.</Typography>}
          </Stack>
        </Box>
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2.5, pt: 1.5 }}><Button onClick={() => setEditing(null)} disabled={busy} size="small">Cancel</Button>
        <Button variant="contained" onClick={saveRow} disabled={busy} size="small" sx={{ fontSize: 11, px: 1.5, py: .55 }}>
          {busy ? 'Saving…' : 'Save reviewed row'}</Button></DialogActions>
    </Dialog>
    <Dialog open={tagDialog} onClose={() => setTagDialog(false)} fullWidth maxWidth="xs"><DialogTitle>Create a custom tag</DialogTitle><DialogContent><TextField autoFocus fullWidth label="Tag name" value={tagName} onChange={event => setTagName(event.target.value)} onKeyDown={event => { if (event.key === 'Enter') void createTag(); }} sx={{ mt: 1 }} /></DialogContent><DialogActions><Button onClick={() => setTagDialog(false)}>Cancel</Button><Button variant="contained" disabled={!tagName.trim()} onClick={createTag}>Create</Button></DialogActions></Dialog>
  </Box>;
}

function ProgressPill({ label, done, active = false }: { label: string; done: boolean; active?: boolean }) {
  return <Chip size="small" icon={done ? <CheckCircleOutlineRoundedIcon /> : undefined} label={label} sx={{ height: 25, fontSize: 10, bgcolor: done ? c.sageTint : active ? c.inkBlack : '#F1EFEA', color: active ? 'white' : c.inkBlack, '& .MuiChip-icon': { color: c.sagePositive, ml: .7 } }} />;
}
