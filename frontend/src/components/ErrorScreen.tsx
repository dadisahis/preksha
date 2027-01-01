import { Box, Button, Stack, Typography } from '@mui/material';
import ErrorOutlineRoundedIcon from '@mui/icons-material/ErrorOutlineRounded';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import ArrowBackRoundedIcon from '@mui/icons-material/ArrowBackRounded';
import { BrandMark } from '@/components/PrekshaMark';
import { prekshaColors as c } from '@/theme';

export function ErrorScreen({ title, description, detail, onRetry, retryLabel = 'Try again', onBack, backLabel = 'Go back' }: {
  title: string;
  description: string;
  detail?: string | null;
  onRetry: () => void;
  retryLabel?: string;
  onBack?: () => void;
  backLabel?: string;
}) {
  return <Box role="alert" aria-live="assertive" sx={{
    flex: 1, minHeight: 'min(70vh, 620px)', width: '100%', display: 'grid', placeItems: 'center',
    px: { xs: 2, md: 3 }, py: 4,
  }}>
    <Box sx={{ position: 'relative', width: 'min(100%, 540px)', overflow: 'hidden',
      p: { xs: 3, sm: 4 }, borderRadius: 5, border: `1px solid ${c.lavenderBorder}`,
      background: `linear-gradient(145deg, ${c.pureWhite} 8%, ${c.warmIvory} 68%, ${c.lavenderCard} 100%)`,
      boxShadow: '0 18px 48px rgba(60, 42, 67, .08)' }}>
      <Box aria-hidden="true" sx={{ position: 'absolute', width: 180, height: 180, borderRadius: '50%',
        right: -75, top: -95, bgcolor: c.softLavender, opacity: .6 }} />
      <Stack spacing={1.4} sx={{ position: 'relative' }}>
        <BrandMark />
        <Box aria-hidden="true" sx={{ width: 42, height: 42, display: 'grid', placeItems: 'center',
          borderRadius: 2.5, bgcolor: c.terracottaTint, color: c.terracottaDark }}>
          <ErrorOutlineRoundedIcon sx={{ fontSize: 23 }} />
        </Box>
        <Typography component="h1" variant="h2" sx={{ fontSize: { xs: 23, sm: 28 }, lineHeight: 1.2 }}>
          {title}
        </Typography>
        <Typography sx={{ fontSize: 13, lineHeight: 1.65, color: c.warmGrey, maxWidth: 440 }}>
          {description}
        </Typography>
        <Stack direction="row" gap={1} flexWrap="wrap" sx={{ pt: .7 }}>
          <Button variant="contained" onClick={onRetry} startIcon={<RefreshRoundedIcon />} sx={{ borderRadius: 9, px: 2.2 }}>
            {retryLabel}
          </Button>
          {onBack && <Button variant="outlined" onClick={onBack} startIcon={<ArrowBackRoundedIcon />}
            sx={{ borderRadius: 9, px: 2.2, bgcolor: 'rgba(255,255,255,.72)' }}>{backLabel}</Button>}
        </Stack>
        {detail && <Box component="details" sx={{ pt: 1, color: c.warmGrey,
          '& summary': { cursor: 'pointer', fontSize: 11.5, fontWeight: 600 },
          '& p': { mt: .8, mb: 0, fontSize: 11.5, lineHeight: 1.5, overflowWrap: 'anywhere' } }}>
          <summary>Technical details</summary>
          <p>{detail}</p>
        </Box>}
      </Stack>
    </Box>
  </Box>;
}
