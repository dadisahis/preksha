import { Box, CircularProgress, Skeleton, Stack, Typography } from '@mui/material';
import { BrandMark } from '@/components/PrekshaMark';
import { prekshaColors as c } from '@/theme';

const cardSx = {
  border: `1px solid ${c.sandBorder}`,
  borderRadius: '18px',
  bgcolor: 'rgba(255,255,255,.94)',
};
const skeletonSx = {
  bgcolor: 'rgba(181,143,183,.16)',
  '&::after': { background: 'linear-gradient(90deg, transparent, rgba(255,255,255,.76), transparent)' },
};

function Line({ width = '100%', height = 10 }: { width?: number | string; height?: number }) {
  return <Skeleton aria-hidden="true" animation="wave" variant="rounded" width={width} height={height} sx={{ ...skeletonSx, borderRadius: 99 }} />;
}

export function ExploreScenarioCardSkeleton() {
  return <Box aria-hidden="true" sx={{ ...cardSx, minHeight: 202, p: 2.1, display: 'flex', flexDirection: 'column', gap: 1.4 }}>
    <Stack direction="row" justifyContent="space-between" alignItems="center">
      <Line width={82} height={20} /> <Line width={58} height={12} />
    </Stack>
    <Line width="76%" height={17} />
    <Stack spacing={.8}>
      <Line width="100%" height={9} /> <Line width="82%" height={9} />
    </Stack>
    <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mt: 'auto', pt: 1.1, borderTop: `1px solid ${c.sandBorder}` }}>
      <Line width={108} height={11} /> <Line width={105} height={27} />
    </Stack>
  </Box>;
}

export function ExploreRecommendationSkeletons() {
  return <Box role="status" aria-label="Loading suggested scenarios" sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 2 }}>
    {Array.from({ length: 4 }, (_, index) => <ExploreScenarioCardSkeleton key={index} />)}
  </Box>;
}

export function MetricCardSkeleton() {
  return <Box aria-hidden="true" sx={{ ...cardSx, p: 1.7, minHeight: 100 }}>
    <Line width="56%" height={10} />
    <Skeleton aria-hidden="true" animation="wave" variant="text" width="68%" height={34} sx={{ ...skeletonSx, mt: .6 }} />
    <Line width="42%" height={9} />
  </Box>;
}

export function ChartWidgetSkeleton({ height = 190 }: { height?: number }) {
  return <Box aria-hidden="true" sx={{ ...cardSx, p: 2, minHeight: height }}>
    <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
      <Line width="42%" height={12} /> <Line width={52} height={11} />
    </Stack>
    <Stack direction="row" alignItems="flex-end" justifyContent="space-between" spacing={1} sx={{ height: height - 88, pt: 1 }}>
      {[42, 58, 34, 70, 50, 82, 61].map((value, index) => <Skeleton key={index} animation="wave" variant="rounded" width="11%" height={`${value}%`} sx={{ ...skeletonSx, borderRadius: '12px 12px 4px 4px' }} />)}
    </Stack>
    <Stack direction="row" justifyContent="space-between" mt={1.5}>{Array.from({ length: 6 }, (_, i) => <Line key={i} width={27} height={8} />)}</Stack>
  </Box>;
}

export function InsightCardSkeleton() {
  return <Box aria-hidden="true" sx={{ ...cardSx, p: 2, minHeight: 124 }}>
    <Stack direction="row" alignItems="center" spacing={1} mb={1.4}>
      <Skeleton animation="wave" variant="circular" width={28} height={28} sx={skeletonSx} />
      <Line width="46%" height={11} />
    </Stack>
    <Stack spacing={.9}><Line width="90%" /><Line width="100%" /><Line width="67%" /></Stack>
    <Line width="100%" height={25} />
  </Box>;
}

export function TransactionRowSkeleton() {
  return <Stack aria-hidden="true" direction="row" spacing={1.3} alignItems="center" sx={{ py: 1.1 }}>
    <Skeleton animation="wave" variant="circular" width={30} height={30} sx={skeletonSx} />
    <Box sx={{ flex: 1 }}><Line width="42%" /><Line width="27%" height={8} /></Box>
    <Line width={56} height={12} />
  </Stack>;
}

export function TransactionRowsSkeleton({ rows = 4 }: { rows?: number }) {
  return <Box aria-hidden="true" sx={{ ...cardSx, p: 2 }}>
    <Line width={160} height={14} />
    <Stack divider={<Box sx={{ borderBottom: `1px solid ${c.sandBorder}` }} />} mt={1}>
      {Array.from({ length: rows }, (_, index) => <TransactionRowSkeleton key={index} />)}
    </Stack>
  </Box>;
}

export function HomePageSkeleton() {
  return <Stack role="status" aria-label="Loading home overview" spacing={2.2} sx={{ width: '100%', maxWidth: 1180, mx: 'auto' }}>
    <Box><Line width={170} height={25} /><Line width={280} height={11} /></Box>
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr 1fr', lg: 'repeat(4,1fr)' }, gap: 1.4 }}>
      {Array.from({ length: 4 }, (_, index) => <MetricCardSkeleton key={index} />)}
    </Box>
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', lg: '1.35fr 1fr' }, gap: 2 }}>
      <ChartWidgetSkeleton height={250} /><InsightCardSkeleton />
    </Box>
    <TransactionRowsSkeleton rows={3} />
  </Stack>;
}

export function ProfilePageSkeleton() {
  return <Stack role="status" aria-label="Loading profile" spacing={2.5} sx={{ maxWidth: 860, width: '100%', mx: 'auto' }}>
    <Box><Line width={230} height={28} /><Line width={300} height={11} /></Box>
    <Box sx={{ ...cardSx, p: 2.4 }}>
      <Stack direction="row" spacing={1.5} alignItems="center" mb={2}><Skeleton animation="wave" variant="circular" width={54} height={54} sx={skeletonSx} /><Box><Line width={145} /><Line width={95} height={8} /></Box></Stack>
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 1.5 }}>
        {Array.from({ length: 6 }, (_, index) => <Box key={index} sx={{ p: 1.5, borderRadius: 3, bgcolor: 'rgba(242,241,233,.62)' }}><Line width="40%" height={8} /><Line width="72%" height={14} /></Box>)}
      </Box>
    </Box>
    <Box sx={{ ...cardSx, p: 2.4 }}><Line width={170} height={14} /><Stack spacing={1.3} mt={2}>{Array.from({ length: 3 }, (_, index) => <TransactionRowSkeleton key={index} />)}</Stack></Box>
  </Stack>;
}

export function ExplorePageSkeleton() {
  return <Stack role="status" aria-label="Loading Explore" spacing={2.2} sx={{ width: '100%', maxWidth: 1000, mx: 'auto', px: { xs: 2, md: 4 }, py: 2 }}>
    <Stack direction="row" justifyContent="space-between"><Line width={190} height={11} /><Line width={112} height={26} /></Stack>
    <Box sx={{ width: '100%', maxWidth: 680, mx: 'auto', pt: { xs: 3, md: 7 }, textAlign: 'center' }}>
      <Line width="44%" height={34} />
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 1 }}><Line width="72%" height={11} /></Box>
      <Box sx={{ mt: 2.5 }}><Line width="100%" height={48} /></Box>
      <Stack direction="row" justifyContent="center" spacing={1} mt={2}><Line width={94} height={25} /><Line width={110} height={25} /><Line width={112} height={25} /></Stack>
    </Box>
    <ExploreRecommendationSkeletons />
  </Stack>;
}

export function WorkspaceLoader({
  title = 'Loading workspace',
  subtitle = 'Syncing linked accounts...',
}: { title?: string; subtitle?: string }) {
  return <Box role="status" aria-live="polite" sx={{
    minHeight: 'min(70vh, 620px)', flex: 1, display: 'grid', placeItems: 'center',
    px: 2, bgcolor: 'transparent',
  }}>
    <Box sx={{ width: 'min(100%, 340px)', px: 3, py: 3, textAlign: 'center', bgcolor: 'transparent' }}>
      <Box sx={{ position: 'relative', display: 'inline-flex', mb: 1.8 }}>
        <CircularProgress size={54} thickness={2.4} sx={{ color: c.dustyMauve }} />
        <Box sx={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center' }}><BrandMark /></Box>
      </Box>
      <Typography sx={{ fontWeight: 600, fontSize: 15 }}>{title}</Typography>
      <Typography sx={{ color: 'text.secondary', fontSize: 11, mt: .5 }}>{subtitle}</Typography>
    </Box>
  </Box>;
}
