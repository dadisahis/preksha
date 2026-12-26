import { useFinancialData } from '@/context/FinancialData';
import { FinancialDataStatus, FinancialAccounts } from '@/components/FinancialDataPanels';
import {
  Avatar,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Stack,
  Typography,
} from '@mui/material';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import SecurityOutlinedIcon from '@mui/icons-material/SecurityOutlined';
import { PERSONAS, type LanguageCode, type PersonaId } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setLanguage, setPersona } from '@/store/appSlice';
import { prekshaColors } from '@/theme';
import { formatINR } from '@/utils/format';

const LANGUAGE_LABELS: Record<LanguageCode, string> = {
  EN: 'English',
  HI: 'हिन्दी (Devanagari)',
  HINGLISH: 'Hinglish (Conversational)',
};

export function ProfilePage() {
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const { data, loading, error } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];

  if (loading || error || !data) return <FinancialDataStatus />;

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="caption" sx={{ fontWeight: 600 }}>
          Synthetic demo account
        </Typography>
        <Typography variant="h2">Profile &amp; Preferences</Typography>
      </Box>

      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', md: 'minmax(0, 1.2fr) minmax(0, 1fr)' },
          gap: 3,
        }}
      >
        <Card>
          <CardContent sx={{ p: { xs: 3, md: 3.5 } }}>
            <Stack direction="row" spacing={2.5} alignItems="center" mb={3}>
              <Avatar src={persona.avatar} alt={persona.name} sx={{ width: 68, height: 68 }} />
              <Box>
                <Typography variant="h3">{persona.name}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {persona.role} · {persona.city}
                </Typography>
                <Chip
                  size="small"
                  label="Synthetic demo data"
                  sx={{ mt: 0.75, bgcolor: prekshaColors.softLavender }}
                />
              </Box>
            </Stack>

            <Divider sx={{ mb: 2.5 }} />

            <Stack spacing={1.5}>
              <Stack direction="row" justifyContent="space-between">
                <Typography variant="caption">Email</Typography>
                <Typography className="mono" sx={{ fontSize: '0.82rem' }}>
                  {persona.email}
                </Typography>
              </Stack>
              <Stack direction="row" justifyContent="space-between">
                <Typography variant="caption">Phone</Typography>
                <Typography className="mono" sx={{ fontSize: '0.82rem' }}>
                  {persona.phone}
                </Typography>
              </Stack>
              <Stack direction="row" justifyContent="space-between">
                <Typography variant="caption">Country</Typography>
                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                  {data.user.country_code}
                </Typography>
              </Stack>
              <Stack direction="row" justifyContent="space-between">
                <Typography variant="caption">Spendable account balance</Typography>
                <Typography className="mono" sx={{ fontSize: '0.82rem', fontWeight: 600 }}>
                  {data.overview.available_balance_paise === null ? 'Unavailable' : formatINR(persona.availableBalance)}
                </Typography>
              </Stack>
            </Stack>

            <Divider sx={{ my: 2.5 }} />

            <Typography variant="subtitle2" mb={1.25}>
              Switch active demo persona
            </Typography>
            <Stack direction="row" spacing={1.5}>
              {(['ananya', 'ramesh'] as PersonaId[]).map((id) => {
                const p = PERSONAS[id];
                const active = id === personaId;
                return (
                  <Button
                    key={id}
                    variant={active ? 'contained' : 'outlined'}
                    onClick={() => dispatch(setPersona(id))}
                    startIcon={active ? <CheckRoundedIcon fontSize="small" /> : undefined}
                  >
                    {p.name} ({id === 'ananya' ? 'Salaried' : 'Self-employed'})
                  </Button>
                );
              })}
            </Stack>
          </CardContent>
        </Card>

        <Stack spacing={3}>
          <Card>
            <CardContent sx={{ p: 3 }}>
              <Typography variant="h4" mb={0.75}>
                Language preferences
              </Typography>
              <Typography variant="caption" sx={{ display: 'block', mb: 2 }}>
                Ordered preference used for Sarvam intent interpretation and response language.
              </Typography>
              <Stack spacing={1}>
                {data.user.preferred_languages.map((tag, idx) => {
                  const code: LanguageCode | null = tag.toLowerCase().startsWith('hi')
                    ? 'HI' : tag.toLowerCase().startsWith('en') ? 'EN' : null;
                  const active = code === language;
                  return (
                    <Stack
                      key={tag}
                      direction="row"
                      justifyContent="space-between"
                      alignItems="center"
                      onClick={() => { if (code) dispatch(setLanguage(code)); }}
                      sx={{
                        cursor: code ? 'pointer' : 'default',
                        px: 2,
                        py: 1.25,
                        borderRadius: 3,
                        bgcolor: active ? prekshaColors.softLavender : prekshaColors.warmIvory,
                        border: `1px solid ${active ? prekshaColors.dustyMauve : prekshaColors.sandBorder}`,
                      }}
                    >
                      <Typography variant="subtitle2">
                        {idx + 1}. {code ? LANGUAGE_LABELS[code] : tag}
                      </Typography>
                      {active && (
                        <Chip
                          size="small"
                          label="Active"
                          sx={{ bgcolor: prekshaColors.inkBlack, color: prekshaColors.pureWhite }}
                        />
                      )}
                    </Stack>
                  );
                })}
              </Stack>
            </CardContent>
          </Card>

          <Card sx={{ bgcolor: prekshaColors.warmIvory }}>
            <CardContent sx={{ p: 3 }}>
              <Stack direction="row" spacing={1} alignItems="center" mb={1}>
                <SecurityOutlinedIcon fontSize="small" />
                <Typography variant="subtitle2">Privacy &amp; AI disclosure</Typography>
              </Stack>
              <Typography variant="caption" sx={{ display: 'block', lineHeight: 1.55 }}>
                Preksha keeps all financial calculations deterministic in Python. Raw audio and
                transcripts are not persisted by default. When live voice or chat is enabled, only
                minimal scenario context is sent to hosted Sarvam services.
              </Typography>
            </CardContent>
          </Card>
        </Stack>
      </Box>
      <FinancialAccounts />
    </Stack>
  );
}
