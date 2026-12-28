import { Box, IconButton, Stack, Table, TableBody, TableCell, TableHead, TableRow, Tooltip, Typography } from '@mui/material';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import EditOutlinedIcon from '@mui/icons-material/EditOutlined';
import type { AccountData } from '@/api/financial';
import type { ManagedTransaction } from '@/api/transactions';
import { TransactionAccountPill, TransactionPill, TransactionTagPill, transactionCategories, transactionLabel } from '@/components/TransactionControls';
import { prekshaColors as c } from '@/theme';
import { formatINR } from '@/utils/format';

const dateText = (value: string) => new Date(value + 'T12:00:00').toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });

export function TransactionTable({ items, accounts, onEdit, surface = 'default' }: {
  items: ManagedTransaction[]; accounts: AccountData[]; onEdit?: (item: ManagedTransaction) => void;
  surface?: 'default' | 'home';
}) {
  return <Box sx={{ overflowX: 'auto' }}><Table size="small" sx={{
    minWidth: onEdit ? 830 : 750,
    '& .MuiTableBody-root .MuiButtonBase-root:not(.MuiIconButton-root)': { fontSize: 11.5, minHeight: 24 },
  }}>
    <TableHead><TableRow sx={{ bgcolor: surface === 'home' ? '#F6F0F8' : '#F5F3ED' }}>
      {['Date', 'Merchant & Category', 'Account', 'AI & Custom Tags', 'Amount', ...(onEdit ? ['Edit'] : [])].map(title =>
        <TableCell key={title} align={title === 'Amount' || title === 'Edit' ? 'right' : 'left'} sx={{ fontSize: 12, fontWeight: 550, color: c.warmGrey, py: 1.15, borderColor: surface === 'home' ? c.lavenderBorder : '#ECE9E5' }}>{title}</TableCell>)}
    </TableRow></TableHead>
    <TableBody>{items.map(item => {
      const account = accounts.find(value => value.id === item.account_id);
      const title = item.counterparty_name || item.description || 'Transaction';
      const positive = item.amount_paise > 0;
      const category = transactionCategories[item.category ?? ''] ?? transactionLabel(item.kind);
      return <TableRow key={item.id} hover sx={{ '& td': { borderColor: '#F0EEEA', py: 1.05 } }}>
        <TableCell sx={{ whiteSpace: 'nowrap', fontSize: 12, fontWeight: 550 }}>{dateText(item.occurred_on)}</TableCell>
        <TableCell><Box sx={{ minWidth: 0 }}><Typography sx={{ fontSize: 13, fontWeight: 600, lineHeight: 1.3 }}>{title}</Typography>
          <Typography variant="caption" sx={{ fontSize: 11.5, display: 'block' }}>{item.description && item.counterparty_name ? `${category} · ${item.description}` : category}{item.payment_channel ? ` · ${item.payment_channel.toUpperCase()}` : ''}</Typography></Box></TableCell>
        <TableCell sx={{ whiteSpace: 'nowrap' }}><TransactionAccountPill name={account?.institution_name ?? account?.name ?? 'Account'} suffix={account?.account_suffix} kind={account?.kind} /></TableCell>
        <TableCell sx={{ minWidth: 170 }}><Stack direction="row" gap={.4} flexWrap="wrap" alignItems="center">{item.tags.map(value => <TransactionTagPill key={value.id} name={value.name} />)}
          {onEdit && <TransactionPill onClick={() => onEdit(item)} icon={<AddRoundedIcon />}>Tag</TransactionPill>}</Stack></TableCell>
        <TableCell align="right" sx={{ color: positive ? c.sagePositive : c.terracottaDark, fontSize: 13, fontWeight: 650, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' }}>{positive ? '+' : '−'}{formatINR(Math.abs(item.amount_paise) / 100)}</TableCell>
        {onEdit && <TableCell align="right"><Tooltip title="Edit category and tags"><IconButton size="small" aria-label={`Edit ${title}`} onClick={() => onEdit(item)}><EditOutlinedIcon sx={{ fontSize: 15, color: c.warmGrey }} /></IconButton></Tooltip></TableCell>}
      </TableRow>;
    })}</TableBody>
  </Table></Box>;
}
