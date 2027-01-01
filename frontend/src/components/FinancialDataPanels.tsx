import { Box, Button, Card, CardContent, Stack, Typography } from '@mui/material';
import ReceiptLongOutlinedIcon from '@mui/icons-material/ReceiptLongOutlined';
import { Link } from 'react-router-dom';
import { useFinancialData } from '@/context/FinancialData';
import { TransactionTable } from '@/components/TransactionTable';
import { ErrorScreen } from '@/components/ErrorScreen';
import { WorkspaceLoader } from '@/components/LoadingStates';
import { prekshaColors } from '@/theme';

const amount = (paise: number, currency = 'INR') =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency }).format(paise / 100);

export function FinancialDataStatus() {
  const { loading, error, reload } = useFinancialData();
  if (loading) return <WorkspaceLoader title="Loading your finances" subtitle="Opening your account activity..." />;
  return <ErrorScreen title="We couldn't open your finances"
    description="Your account information is temporarily unavailable. Try again to reload this page."
    detail={error} onRetry={reload} />;
}

export function FinancialAccounts() {
  const { data } = useFinancialData();
  if (!data) return null;
  return <Card><CardContent>
    <Typography variant="h4" mb={2}>Accounts</Typography>
    <Stack spacing={2}>
      {data.accounts.map((account) => <Stack key={account.id} direction="row" justifyContent="space-between">
        <div>
          <Typography variant="subtitle2">{account.name}</Typography>
          <Typography variant="caption">{account.institution_name} · {account.kind.replaceAll('_', ' ')}</Typography>
        </div>
        <div>
          <Typography align="right">{account.latest_balance
            ? amount(account.latest_balance.balance_paise, account.currency_code) : 'Balance unavailable'}</Typography>
          <Typography variant="caption">{account.latest_balance ? 'As of ' + account.latest_balance.as_of : ''}</Typography>
        </div>
      </Stack>)}
      {data.accounts.length === 0 && <Typography>No accounts recorded.</Typography>}
    </Stack>
  </CardContent></Card>;
}

export function RecentTransactions() {
  const { data } = useFinancialData();
  if (!data) return null;
  const oldest = data.transactions.at(-1)?.occurred_on;
  const range = oldest ? `?start_date=${oldest.slice(0, 7)}-01&end_date=${data.overview.as_of}` : '';
  return <Card sx={{ background: 'linear-gradient(180deg, #F6F0F8 0%, #FFFFFF 100%)', borderColor: prekshaColors.lavenderBorder }}><CardContent sx={{ p: 3 }}>
    <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
      <Stack direction="row" alignItems="center" spacing={0.85}>
        <ReceiptLongOutlinedIcon sx={{ fontSize: 18, color: prekshaColors.dustyMauve }} />
        <Typography variant="h4">Recent account transactions</Typography>
      </Stack>
      <Typography component={Link} to={`/transactions${range}`} variant="caption" sx={{ color: prekshaColors.inkBlack, textDecoration: 'underline', textUnderlineOffset: '3px', whiteSpace: 'nowrap' }}>View all</Typography>
    </Stack>
    {data.transactions.length ? <Box sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2.5, overflow: 'hidden' }}>
      <TransactionTable items={data.transactions} accounts={data.accounts} surface="home" />
    </Box> :
      <Stack spacing={.6}>
        <Typography variant="body2">No transactions recorded yet.</Typography>
        <Typography variant="caption">Add a bank statement to start building your transaction history.</Typography>
        <Button component={Link} to="/transactions/upload" variant="outlined" size="small" sx={{ alignSelf: 'flex-start', mt: .5 }}>Upload a statement</Button>
      </Stack>}
  </CardContent></Card>;
}
