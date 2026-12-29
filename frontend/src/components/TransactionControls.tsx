import { useId, useState, type MouseEvent, type ReactNode } from 'react';
import { Box, ButtonBase, InputBase, Popover, Typography } from '@mui/material';
import AccountBalanceWalletOutlinedIcon from '@mui/icons-material/AccountBalanceWalletOutlined';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import ExploreOutlinedIcon from '@mui/icons-material/ExploreOutlined';
import AutoAwesomeRoundedIcon from '@mui/icons-material/AutoAwesomeRounded';
import PersonRoundedIcon from '@mui/icons-material/PersonRounded';
import FileUploadOutlinedIcon from '@mui/icons-material/FileUploadOutlined';
import AllInboxRoundedIcon from '@mui/icons-material/AllInboxRounded';
import AutorenewRoundedIcon from '@mui/icons-material/AutorenewRounded';
import AccountBalanceRoundedIcon from '@mui/icons-material/AccountBalanceRounded';
import CreditCardRoundedIcon from '@mui/icons-material/CreditCardRounded';
import KeyboardArrowDownRoundedIcon from '@mui/icons-material/KeyboardArrowDownRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import CalendarTodayRoundedIcon from '@mui/icons-material/CalendarTodayRounded';
import { prekshaColors as c } from '@/theme';

export const transactionCategories: Record<string, string> = {
  groceries: 'Groceries', food_delivery: 'Food delivery', dining_out: 'Dining out', cabs: 'Cabs',
  metro: 'Metro', bus: 'Bus', fuel: 'Fuel', medicine: 'Medicine', medical_consultation: 'Medical care',
  rent: 'Rent', utilities: 'Utilities', shopping: 'Shopping', education: 'Education',
  loan_interest: 'Loan interest', discretionary: 'Discretionary', business_expenses: 'Business expenses',
  customer_refund: 'Customer refund', family_support: 'Family support', insurance: 'Insurance',
  inventory: 'Inventory', personal_care: 'Personal care', subscriptions: 'Subscriptions', travel: 'Travel',
  vehicle_maintenance: 'Vehicle maintenance',
  salary: 'Salary', client_payment: 'Client payment', business_income: 'Business income', other_income: 'Other income',
};
export const transactionCategoryOptions = Object.entries(transactionCategories);
const incomeCategoryKeys = new Set(['salary', 'client_payment', 'business_income', 'other_income']);
export const transactionCategoryOptionsForKind = (kind: string | null | undefined) =>
  kind === 'income' ? transactionCategoryOptions.filter(([key]) => incomeCategoryKeys.has(key))
    : kind === 'expense' ? transactionCategoryOptions.filter(([key]) => !incomeCategoryKeys.has(key)) : [];
export const transactionLabel = (value: string) => value.replaceAll('_', ' ').replace(/\b\w/g, letter => letter.toUpperCase());

type Tone = 'lavender' | 'sage' | 'sand' | 'peach';
const tones: Record<Tone, { background: string; foreground: string }> = {
  lavender: { background: c.softLavender, foreground: '#845987' },
  sage: { background: c.sageTint, foreground: c.sagePositive },
  sand: { background: '#F1EFE7', foreground: '#776A4E' },
  peach: { background: c.terracottaTint, foreground: c.terracottaDark },
};

export function TransactionGlyph({ category, kind, accountKind, tone, size = 30 }: {
  category?: string | null; kind?: string | null; accountKind?: string | null; tone?: Tone; size?: number;
}) {
  const chosen: Tone = tone ?? (accountKind === 'credit_card' ? 'peach' : accountKind === 'bank_savings' ? 'sage'
    : accountKind === 'bank_current' ? 'sand' : accountKind === 'all' ? 'lavender' : accountKind === 'bank' ? 'sage'
    : kind === 'income' ? 'sage' : category === 'rent' ? 'lavender'
      : ['food_delivery', 'dining_out', 'groceries'].includes(category ?? '') ? 'peach' : 'sand');
  const Icon = accountKind === 'all' ? AllInboxRoundedIcon : accountKind === 'bank_savings' ? AutorenewRoundedIcon
    : accountKind === 'bank_current' ? AccountBalanceRoundedIcon : accountKind === 'credit_card' ? CreditCardRoundedIcon
      : accountKind === 'bank' ? AccountBalanceRoundedIcon
    : kind === 'income' ? ExploreOutlinedIcon : category === 'rent' ? HomeRoundedIcon
      : ['food_delivery', 'dining_out', 'groceries'].includes(category ?? '') ? PersonRoundedIcon
        : category === 'travel' ? FileUploadOutlinedIcon : AutoAwesomeRoundedIcon;
  return <Box aria-hidden="true" sx={{ width: size, height: size, flexShrink: 0, borderRadius: '50%', bgcolor: tones[chosen].background,
    display: 'grid', placeItems: 'center', color: tones[chosen].foreground }}><Icon sx={{ fontSize: size * .53 }} /></Box>;
}

export function TransactionPill({ children, tone = 'sand', icon, onClick, selected = false }: {
  children: ReactNode; tone?: Tone; icon?: ReactNode; onClick?: () => void; selected?: boolean;
}) {
  const color = selected ? { background: c.inkBlack, foreground: '#fff' } : tones[tone];
  return <ButtonBase component={onClick ? 'button' : 'span'} onClick={onClick} sx={{ display: 'inline-flex', alignItems: 'center', gap: .45,
    borderRadius: 999, px: .8, minHeight: 22, maxWidth: '100%', bgcolor: color.background, color: color.foreground,
    border: `1px solid ${selected ? c.inkBlack : 'rgba(96,78,81,.06)'}`, fontSize: 10.5, fontWeight: 550, fontFamily: '"Commissioner", sans-serif', whiteSpace: 'nowrap',
    '&:hover': onClick ? { filter: 'brightness(.96)' } : undefined }}>
    {icon && <Box component="span" sx={{ display: 'inline-flex', '& svg': { fontSize: 12 } }}>{icon}</Box>}
    <Box component="span" sx={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{children}</Box>
  </ButtonBase>;
}

export function TransactionSelector({ label, value, options, onChange, minWidth = 148, icon, variant = 'pill', allowClear = true }: {
  label: string; value: string; options: Array<[string, string]>; onChange: (value: string) => void; minWidth?: number; icon?: ReactNode;
  variant?: 'pill' | 'field'; allowClear?: boolean;
}) {
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);
  const current = options.find(([key]) => key === value)?.[1] ?? label;
  function choose(next: string) { onChange(next); setAnchor(null); }
  return <>
    <ButtonBase component="button" type="button" aria-label={label} aria-haspopup="listbox" aria-expanded={Boolean(anchor)}
      onClick={(event: MouseEvent<HTMLElement>) => setAnchor(event.currentTarget)}
      sx={{ height: variant === 'field' ? 36 : 24, minWidth: variant === 'field' ? 0 : minWidth,
        width: variant === 'field' ? '100%' : undefined, maxWidth: variant === 'field' ? 'none' : 225,
        px: variant === 'field' ? 1.2 : .9, gap: .5, justifyContent: 'flex-start', borderRadius: variant === 'field' ? 2 : 999,
        border: `1px solid ${c.sandBorder}`, bgcolor: variant === 'field' ? c.pureWhite : value ? c.softLavender : '#F8F6F1', color: c.inkBlack,
        fontFamily: '"Commissioner", sans-serif', fontSize: variant === 'field' ? 12.5 : 10.5, fontWeight: 550, whiteSpace: 'nowrap',
        '&:hover': { bgcolor: c.softLavender } }}>
      {icon && <Box component="span" sx={{ display: 'inline-flex', color: c.dustyMauve, '& svg': { fontSize: 12 } }}>{icon}</Box>}
      <Box component="span" sx={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{current}</Box>
      <KeyboardArrowDownRoundedIcon sx={{ fontSize: 13, ml: 'auto', color: c.warmGrey }} />
    </ButtonBase>
    <Popover open={Boolean(anchor)} anchorEl={anchor} onClose={() => setAnchor(null)} anchorOrigin={{ vertical: 'bottom', horizontal: 'left' }}
      slotProps={{ paper: { sx: { mt: .4, minWidth: Math.max(minWidth, 148), maxWidth: 280, maxHeight: 245,
        p: .45, border: `1px solid ${c.sandBorder}`, borderRadius: 2.5, boxShadow: '0 10px 30px rgba(31,25,32,.12)' } } }}>
      <Box role="listbox" aria-label={label} sx={{ display: 'grid', gap: .1 }}>
        {(allowClear ? [["", label] as [string, string], ...options] : options).map(([key, name]) => <ButtonBase key={key} component="button" type="button" role="option" aria-selected={value === key}
          onClick={() => choose(key)} sx={{ minHeight: 27, px: .9, py: .45, display: 'flex', justifyContent: 'space-between', gap: 1,
            textAlign: 'left', borderRadius: 1.5, bgcolor: value === key ? c.softLavender : 'transparent',
            fontFamily: '"Commissioner", sans-serif', fontSize: 10.5, fontWeight: value === key ? 600 : 450,
            '&:hover': { bgcolor: c.warmIvory } }}>
          <span>{name}</span>{value === key && <CheckRoundedIcon sx={{ fontSize: 13, color: c.dustyMauve }} />}
        </ButtonBase>)}
      </Box>
    </Popover>
  </>;
}

export function TransactionFormField({ label, value, onChange, type = 'text', inputMode, multiline = false, maxLength }: {
  label: string; value: string; onChange: (value: string) => void; type?: string;
  inputMode?: 'text' | 'decimal' | 'numeric'; multiline?: boolean; maxLength?: number;
}) {
  const id = useId();
  return <Box sx={{ display: 'grid', gap: .55, minWidth: 0 }}>
    <Typography component="label" htmlFor={id} sx={{ fontSize: 11, fontWeight: 600, color: c.warmGrey }}>{label}</Typography>
    <InputBase id={id} type={type} value={value} onChange={event => onChange(event.target.value)}
      inputMode={inputMode} inputProps={{ maxLength }} multiline={multiline} minRows={multiline ? 2 : undefined} fullWidth
      sx={{ minHeight: multiline ? 68 : 36, px: 1.2, py: multiline ? .8 : 0, bgcolor: c.pureWhite,
        border: `1px solid ${c.sandBorder}`, borderRadius: 2, fontFamily: '"Commissioner", sans-serif', fontSize: 12.5,
        '&.Mui-focused': { borderColor: c.dustyMauve }, '& input, & textarea': { p: 0 } }} />
  </Box>;
}

export function TransactionTagPill({ name, onClick, selected = false }: { name: string; onClick?: () => void; selected?: boolean }) {
  return <TransactionPill tone="lavender" icon={<AutoAwesomeRoundedIcon />} onClick={onClick} selected={selected}>#{name}</TransactionPill>;
}

export function TransactionDateField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return <Box component="label" sx={{ display: 'inline-flex', alignItems: 'center', gap: .45, height: 24, px: .8,
    border: `1px solid ${c.sandBorder}`, borderRadius: 999, bgcolor: '#F8F6F1', color: c.warmGrey,
    fontFamily: '"Commissioner", sans-serif', fontSize: 10.5, whiteSpace: 'nowrap' }}>
    <CalendarTodayRoundedIcon sx={{ fontSize: 12, color: c.dustyMauve }} />
    <span>{label}</span>
    <Box component="input" type="date" aria-label={`${label} date`} value={value} onChange={event => onChange(event.target.value)}
      sx={{ width: 112, minWidth: 0, border: 0, outline: 0, bgcolor: 'transparent', color: c.inkBlack,
        fontFamily: '"Commissioner", sans-serif', fontSize: 10.5, '&::-webkit-calendar-picker-indicator': { width: 10, cursor: 'pointer' } }} />
  </Box>;
}

export function TransactionAccountPill({ name, suffix, kind }: { name: string; suffix?: string | null; kind?: string | null }) {
  return <TransactionPill tone={kind === 'credit_card' ? 'peach' : 'sand'} icon={<AccountBalanceWalletOutlinedIcon />}>
    {name}{suffix ? ` ·${suffix}` : ''}
  </TransactionPill>;
}
