import {
  Alert, Button, Card, CardContent, Stack, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, Typography,
} from '@mui/material';
import { useFinancialData } from '@/context/FinancialData';

const amount = (paise: number, currency = 'INR') =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency }).format(paise / 100);

export function FinancialDataStatus() {
  const { loading, error, reload } = useFinancialData();
  return <Alert severity={loading ? 'info' : 'error'} action={
    !loading && <Button color="inherit" onClick={reload}>Retry</Button>
  }>{loading ? 'Loading financial data…' : error}</Alert>;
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
  return <Card><CardContent>
    <Typography variant="h4" mb={2}>Recent account transactions</Typography>
    <TableContainer><Table size="small">
      <TableHead><TableRow>
        <TableCell>Date</TableCell><TableCell>Description</TableCell><TableCell>Account</TableCell>
        <TableCell>Channel</TableCell><TableCell>Type</TableCell><TableCell align="right">Amount</TableCell>
      </TableRow></TableHead>
      <TableBody>{data.transactions.map((entry) => {
        const account = data.accounts.find((item) => item.id === entry.account_id);
        return <TableRow key={entry.id}>
          <TableCell>{entry.occurred_on}</TableCell><TableCell>{entry.description ?? '—'}</TableCell>
          <TableCell>{account?.name ?? entry.account_id}</TableCell>
          <TableCell>{entry.payment_channel?.replaceAll('_', ' ') ?? '—'}</TableCell>
          <TableCell>{entry.kind}</TableCell>
          <TableCell align="right">{amount(entry.amount_paise, account?.currency_code)}</TableCell>
        </TableRow>;
      })}</TableBody>
    </Table></TableContainer>
    {data.transactions.length === 0 && <Typography>No transactions recorded.</Typography>}
  </CardContent></Card>;
}
